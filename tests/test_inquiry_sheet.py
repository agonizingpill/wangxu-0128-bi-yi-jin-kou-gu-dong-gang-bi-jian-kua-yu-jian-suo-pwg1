"""询价单行为：同款一照、代际缓存、撤回失效与签发幂等。"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest

from domain import appraisals, catalogs, nibs, queries, translations
from domain.nib_translation import find_nibs
from domain.seed import seed
from runtime import dispatch
from runtime.errors import BusinessError
from runtime.storage import transaction

# 买家用英文查同宽细尖。
ENGLISH_INQUIRY = {"term": "fine", "language": "en", "width_hundredths": 44}


class InquirySheetTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory())
        self.path = Path(self.directory) / "test.sqlite3"
        with transaction(self.path) as conn:
            seed(conn)
            catalogs.apply(conn, {"ref": "pen-8", "maker": "恒墨", "model": "No.8", "decade": 1912}, "operator")
            nibs.apply(conn, {"ref": "nib-8", "catalog_key": "pen-8", "grade": "F", "width": 45, "catalogs": "pen-8"}, "operator")
            translations.apply(conn, {"ref": "tr-8", "nib_key": "nib-8", "language": "en", "term": "fine", "approved": True, "nibs": "nib-8"}, "operator")
            queries.apply(conn, {"ref": "ask-8", "translation_key": "tr-8", "buyer": "沐藏", "year": 2026, "translations": "tr-8"}, "operator")
            appraisals.apply(conn, {"ref": "app-8", "query_key": "ask-8", "evidence": "刻痕照片", "confidence": 90, "queries": "ask-8"}, "operator")

    def register_receipts(self, count):
        with transaction(self.path) as conn:
            for index in range(count):
                appraisals.apply(conn, {
                    "ref": f"app-4-{index:02d}",
                    "query_key": "ask-1908",
                    "evidence": "刻痕照片",
                    "confidence": 94,
                    "queries": "ask-1908",
                }, "operator")

    def inquire(self, conn):
        return find_nibs(conn, dict(ENGLISH_INQUIRY), "viewer")

    def test_both_models_reported_with_one_photo_each(self):
        self.register_receipts(12)  # 四号晚到的同图鉴定记录
        with transaction(self.path, write=False) as conn:
            result = self.inquire(conn)
        self.assertEqual(result["status"], "matches")
        # 询价单上两款都要报，每款只附一张有出处的照片。
        self.assertEqual(len(result["matches"]), 2)
        first, second = result["matches"]
        # 四号德文底片的刻痕更可信，英文附照方便买家自己认字。
        self.assertEqual((first["model"], first["source_language"]), ("No.4", "de"))
        self.assertEqual((second["model"], second["source_language"]), ("No.8", "en"))
        self.assertEqual(first["evidence_ref"], "app-1908")
        self.assertEqual(second["evidence_ref"], "app-8")
        self.assertTrue(all(len(match["revisions"]) == 4 for match in result["matches"]))

    def test_forty_inquiries_mostly_under_four_milliseconds(self):
        self.register_receipts(64)  # 补登64份同图回执
        timings = []
        with transaction(self.path, write=False) as conn:
            for _ in range(40):  # 连查40次
                start = time.perf_counter()
                self.inquire(conn)
                timings.append(time.perf_counter() - start)
        slow = sum(1 for elapsed in timings if elapsed > 0.004)
        self.assertLessEqual(slow, 2)  # 至少38次在4毫秒内拿到结果

    def test_withdrawn_translation_photo_is_detached(self):
        self.register_receipts(4)
        with transaction(self.path) as conn:
            before = self.inquire(conn)
            self.assertEqual(len(before["matches"]), 2)
            translations.withdraw(conn, {"ref": "tr-1908", "expected_revision": 1, "reason": "译本撤回"}, "admin")
            after = self.inquire(conn)  # 译本撤回后再查
        # 只能附仍有效的照片。
        self.assertEqual([match["model"] for match in after["matches"]], ["No.8"])

    def test_signed_sheet_replays_without_reissuing_and_keeps_photo(self):
        body = {"ref": "app-8-followup", "query_key": "ask-8", "evidence": "刻痕照片", "confidence": 90, "queries": "ask-8"}
        first = dispatch.invoke("appraisal", body, "operator", self.path, request_key="sheet-7")
        second = dispatch.invoke("appraisal", body, "operator", self.path, request_key="sheet-7")
        # 原单重试不重复签发。
        self.assertEqual(first, second)
        with transaction(self.path) as conn:
            self.assertEqual(appraisals.current(conn, "app-8-followup")["revision"], 1)
            queries.withdraw(conn, {"ref": "ask-8", "expected_revision": 1, "reason": "译本撤回"}, "admin")
            past = appraisals.history(conn, {"ref": "app-8-followup"}, "operator")
        # 凭单号仍能查到当时签的是哪张照片。
        self.assertEqual(past["revisions"][0]["evidence"], "刻痕照片")

    def test_reused_key_with_different_body_conflicts(self):
        body = {"ref": "app-keyed", "query_key": "ask-8", "evidence": "刻痕照片", "confidence": 90, "queries": "ask-8"}
        dispatch.invoke("appraisal", body, "operator", self.path, request_key="sheet-9")
        with self.assertRaises(BusinessError):
            dispatch.invoke("appraisal", {**body, "confidence": 91}, "operator", self.path, request_key="sheet-9")

    def test_sign_and_withdraw_submitted_together(self):
        body = {"ref": "app-race", "query_key": "ask-8", "evidence": "刻痕照片", "confidence": 90, "queries": "ask-8"}

        def sign():
            try:
                return dispatch.invoke("appraisal", body, "operator", self.path, request_key="race-1")
            except BusinessError as error:
                return error.payload()

        def withdraw():
            try:
                return dispatch.invoke("withdraw-query", {"ref": "ask-8", "expected_revision": 1, "reason": "译本撤回"}, "admin", self.path)
            except BusinessError as error:
                return error.payload()

        # 签单和撤回同时提交。
        with ThreadPoolExecutor(max_workers=2) as pool:
            signed, _ = list(pool.map(lambda task: task(), (sign, withdraw)))

        with transaction(self.path, write=False) as conn:
            receipt = appraisals.current(conn, "app-race")
            sheet = queries.current(conn, "ask-8")
        if receipt is None:
            # 撤回先落库：签单干净失败，且失败不留回执记录。
            self.assertEqual(signed["error"], "stale_reference")
            self.assertEqual(sheet["withdrawn"], 1)
            with self.assertRaises(BusinessError):
                dispatch.invoke("appraisal", body, "operator", self.path, request_key="race-1")
        else:
            # 签单先落库：只签发一次，重试凭原单号仍取回同一张回执。
            self.assertEqual(receipt["revision"], 1)
            replay = dispatch.invoke("appraisal", body, "operator", self.path, request_key="race-1")
            self.assertEqual(replay["ref"], "app-race")


if __name__ == "__main__":
    unittest.main()
