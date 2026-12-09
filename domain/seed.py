"""Install stable fixtures and replay the actual command handlers."""
import json
from pathlib import Path

from domain import catalogs, nibs, translations, queries, appraisals
from runtime.errors import BusinessError

DATA = Path(__file__).resolve().parents[1] / "fixtures" / "desk.json"
MODULES = {
    'catalogs': catalogs,
    'nibs': nibs,
    'translations': translations,
    'queries': queries,
    'appraisals': appraisals,
}


def samples():
    return json.loads(DATA.read_text(encoding="utf-8"))


def seed(conn):
    source = samples()
    for key, module in MODULES.items():
        record = source[key]
        if module.current(conn, record["ref"]) is None:
            module.apply(conn, record, "operator")
    return {"examples": len(source), "desk": 'app-1908'}


def demo(conn):
    source = samples()
    target = source['appraisals']["ref"]
    clean = appraisals.inspect(conn, {"ref": target}, "viewer")
    changed = {**source['appraisals'], **{'confidence': 20}, "ref": "correction-example"}
    try:
        appraisals.apply(conn, changed, "operator")
    except BusinessError as error:
        dirty = error.payload()
    else:
        raise RuntimeError("Dirty example unexpectedly accepted")
    reference = source['catalogs']["ref"]
    stop = catalogs.withdraw(conn, {"ref": reference, "expected_revision": 1, "reason": "source change"}, "admin")
    now = appraisals.inspect(conn, {"ref": target}, "viewer")
    return {"result": clean, "dirty": dirty, "source_revision": stop, "current_view": now}
