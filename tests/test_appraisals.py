"""Business and revision contract for 鉴定回执."""
from domain import appraisals
from runtime.errors import BusinessError
from tests.support import BusinessCase


class AppraisalsTests(BusinessCase):
    kind = 'appraisals'

    def test_seeded_record_applies_domain_rules(self):
        row = appraisals.inspect(self.conn, {"ref": self.payload["ref"]}, "viewer")
        self.assertEqual(row["status"], "current")
        self.assertEqual(row["revision"], 1)
        for field, expected in {'rank': 1, 'score': 94}.items():
            self.assertEqual(row[field], expected, field)

    def test_dirty_input_domain_branch(self):
        with self.assertRaises(BusinessError) as failure:
            appraisals.apply(self.conn, {**self.payload, **{'confidence': 20}, "ref": "dirty"}, "operator")
        self.assertEqual(failure.exception.code, "domain_rejection")
        self.assertIsNone(appraisals.current(self.conn, "dirty"))

    def test_rejects_field_of_wrong_type(self):
        payload = {**self.payload, "ref": "wrong-type", 'query_key': None}
        with self.assertRaises(BusinessError) as failure:
            appraisals.apply(self.conn, payload, "operator")
        self.assertEqual(failure.exception.status, 400)
        self.assertIsNone(appraisals.current(self.conn, "wrong-type"))

    def test_stale_editor_does_not_replace_current_revision(self):
        with self.assertRaises(BusinessError) as failure:
            appraisals.apply(self.conn, self.payload, "operator")
        self.assertEqual(failure.exception.code, "stale_revision")
        self.assertEqual(appraisals.current(self.conn, self.payload["ref"])["revision"], 1)

    def test_revision_chain_retains_source_and_paginates(self):
        ref = self.payload["ref"]
        row = appraisals.apply(self.conn, {**self.payload, "expected_revision": 1, "source": "proof review"}, "operator")
        self.assertEqual((row["revision"], row["prior"], row["source"]), (2, 1, "proof review"))
        history = appraisals.history(self.conn, {"ref": ref, "before_revision": 2, "limit": 1}, "operator")
        self.assertEqual([previous["revision"] for previous in history["revisions"]], [1])
        entries = appraisals.available(self.conn, {"limit": 1}, "viewer")
        self.assertEqual(entries["after"], ref)
        self.assertFalse(appraisals.available(self.conn, {"after": ref}, "viewer")["entries"])

    def test_withdrawal_closes_reference_and_erases_public_fields(self):
        ref = self.payload["ref"]
        result = appraisals.withdraw(self.conn, {"ref": ref, "expected_revision": 1, "reason": "source withdrawn"}, "admin")
        self.assertEqual(result["revision"], 2)
        self.assertEqual(appraisals.inspect(self.conn, {"ref": ref}, "viewer")["status"], "unavailable")
        self.assertEqual(appraisals.available(self.conn, {}, "viewer")["entries"], [])
        with self.assertRaises(BusinessError) as failure:
            appraisals.apply(self.conn, {**self.payload, "expected_revision": 2}, "operator")
        self.assertEqual(failure.exception.code, "withdrawn")

    def test_stale_parent_hides_derived_record(self):
        from domain import queries
        reference = self.payload['queries']
        queries.withdraw(self.conn, {"ref": reference, "expected_revision": 1, "reason": "field correction"}, "admin")
        inspected = appraisals.inspect(self.conn, {"ref": self.payload["ref"]}, "viewer")
        self.assertEqual(inspected, {"ref": self.payload["ref"], "revision": 1, "status": "unavailable"})
        self.assertEqual(appraisals.available(self.conn, {}, "viewer")["entries"], [])

    def test_live_domain_outcome(self):
        from domain import nib_translation

        result = nib_translation.find_nibs(self.conn, {'term': 'fine', 'language': 'en', 'width_hundredths': 44}, "viewer")
        for field, expected in {'status': 'matches', 'query_grade': 'F'}.items():
            self.assertEqual(result[field], expected, field)

    def test_live_dirty_request(self):
        from domain import nib_translation

        result = nib_translation.find_nibs(self.conn, {'term': 'fine broad', 'language': 'en', 'width_hundredths': 44}, "viewer")
        for field, expected in {'status': 'needs_review', 'reason': 'unknown_or_multiple_grades', 'matches': []}.items():
            self.assertEqual(result[field], expected, field)

    def test_source_change_for_live_command(self):
        from domain import nib_translation
        from domain.seed import MODULES, samples

        first_name = next(iter(MODULES))
        source = MODULES[first_name]
        reference = samples()[first_name]["ref"]
        source.withdraw(self.conn, {"ref": reference, "expected_revision": 1, "reason": "retracted"}, "admin")
        result = nib_translation.find_nibs(self.conn, {'term': 'fine', 'language': 'en', 'width_hundredths': 44}, "viewer")
        self.assertNotEqual(result, {'status': 'matches', 'query_grade': 'F'})
        self.assertNotEqual(result['status'], 'matches')

    def test_language_grade_and_width_filter_work_together(self):
        from domain.nib_translation import find_nibs
        normal = {'term': 'fein', 'language': 'de', 'width_hundredths': 45, 'width_margin': 0}
        match, = find_nibs(self.conn, normal, 'viewer')['matches']
        self.assertEqual((match['source_language'], match['width']), ('de', 45))
        self.assertEqual(match['revisions'], [1, 1, 1, 1])
        missed = find_nibs(self.conn, {**normal, 'width_hundredths': 42}, 'viewer')
        self.assertEqual(missed['matches'], [])

    def test_several_languages_share_one_grade_without_fuzzy_extra_fine(self):
        from domain.nib_translation import grade_for
        self.assertEqual(grade_for('FÉIN'), 'F')
        self.assertEqual(grade_for('細字'), 'F')
        self.assertIsNone(grade_for('extra fine'))
