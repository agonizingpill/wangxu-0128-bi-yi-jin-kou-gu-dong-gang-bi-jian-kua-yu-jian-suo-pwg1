"""CLI and HTTP command table for 笔译 · 进口古董钢笔尖跨语检索."""
from domain import catalogs, nibs, translations, queries, appraisals

ALL = ("viewer", "operator", "admin")
TEAM = ("operator", "admin")
ADMIN = ("admin",)

OPERATIONS = {
    'catalog': (catalogs.apply, TEAM),
    'inspect-catalog': (catalogs.inspect, ALL),
    'history-catalog': (catalogs.history, TEAM),
    'withdraw-catalog': (catalogs.withdraw, ADMIN),
    'list-catalog': (catalogs.available, ALL),
    'nib': (nibs.apply, TEAM),
    'inspect-nib': (nibs.inspect, ALL),
    'history-nib': (nibs.history, TEAM),
    'withdraw-nib': (nibs.withdraw, ADMIN),
    'list-nib': (nibs.available, ALL),
    'translation': (translations.apply, TEAM),
    'inspect-translation': (translations.inspect, ALL),
    'history-translation': (translations.history, TEAM),
    'withdraw-translation': (translations.withdraw, ADMIN),
    'list-translation': (translations.available, ALL),
    'query': (queries.apply, TEAM),
    'inspect-query': (queries.inspect, ALL),
    'history-query': (queries.history, TEAM),
    'withdraw-query': (queries.withdraw, ADMIN),
    'list-query': (queries.available, ALL),
    'appraisal': (appraisals.apply, TEAM),
    'inspect-appraisal': (appraisals.inspect, ALL),
    'history-appraisal': (appraisals.history, TEAM),
    'withdraw-appraisal': (appraisals.withdraw, ADMIN),
    'list-appraisal': (appraisals.available, ALL),
}

# Reads and policy-sensitive outcomes observe the newest upstream versions.
NO_REPLAY = frozenset({
    'inspect-catalog',
    'history-catalog',
    'withdraw-catalog',
    'list-catalog',
    'nib',
    'inspect-nib',
    'history-nib',
    'withdraw-nib',
    'list-nib',
    'translation',
    'inspect-translation',
    'history-translation',
    'withdraw-translation',
    'list-translation',
    'query',
    'inspect-query',
    'history-query',
    'withdraw-query',
    'list-query',
    'appraisal',
    'inspect-appraisal',
    'history-appraisal',
    'withdraw-appraisal',
    'list-appraisal',
})


from domain import nib_translation
OPERATIONS['find-imported-nibs'] = (nib_translation.find_nibs, ('viewer', 'operator', 'admin'))
NO_REPLAY = NO_REPLAY | {'find-imported-nibs'}
