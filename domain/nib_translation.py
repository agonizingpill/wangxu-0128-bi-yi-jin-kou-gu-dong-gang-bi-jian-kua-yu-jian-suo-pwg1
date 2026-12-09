"""Resolve old pen-nib terms with source-aware multilingual search."""
from dataclasses import dataclass
import re
import unicodedata

from domain import appraisals, catalogs, nibs, queries, translations
from domain.contract import require_int, require_text

LANE = {
    'f': 'F', 'fein': 'F', 'fine': 'F', 'fin': 'F', '細字': 'F', '细字': 'F',
    'm': 'M', 'mittel': 'M', 'medium': 'M', 'moyen': 'M', '中字': 'M',
    'b': 'B', 'breit': 'B', 'broad': 'B', 'large': 'B', '粗字': 'B',
}


@dataclass(frozen=True)
class Match:
    reference: str
    maker: str
    model: str
    year: int
    grade: str
    width: int
    mark: str
    term: str
    language: str
    revisions: tuple
    distance: int
    confidence: int


def fold(value):
    expanded = unicodedata.normalize('NFKD', value.casefold())
    return ''.join(ch for ch in expanded if not unicodedata.combining(ch))


def grade_for(value):
    words = re.findall(r'[a-z]+|[\u3400-\u9fff]+', fold(value))
    if 'extra' in words or 'double' in words:
        return None
    grades = {LANE[word] for word in words if word in LANE}
    return next(iter(grades)) if len(grades) == 1 else None


def match_inventory(conn, grade, lang, target, margin, first_year, last_year):
    rows = conn.execute('SELECT ref FROM appraisals_current WHERE confidence>=70 ORDER BY ref')
    for row in rows:
        proof = appraisals.read_live(conn, row['ref'])
        if proof is None:
            continue
        order = queries.read_live(conn, proof['queries_ref'])
        translation = translations.read_live(conn, order['translations_ref'])
        nib = nibs.read_live(conn, translation['nibs_ref'])
        parent = catalogs.read_live(conn, nib['catalogs_ref'])
        distance = abs(nib['width'] - target)
        if not translation['approved'] or nib['grade'] != grade:
            continue
        if grade_for(translation['term']) != grade and translation['language'] != lang:
            continue
        if distance > margin or not first_year <= parent['decade'] <= last_year:
            continue
        yield Match(proof['ref'], parent['maker'], parent['model'], parent['decade'], nib['grade'], nib['width'],
                    proof['evidence'], translation['term'], translation['language'],
                    (parent['revision'], nib['revision'], translation['revision'], proof['revision']), distance,
                    proof['confidence'])


def find_nibs(conn, body, role):
    words = require_text(body, 'term', limit=120)
    language = require_text(body, 'language', limit=12, default='en').casefold()
    width = require_int(body, 'width_hundredths', 1, 100)
    margin = require_int(body, 'width_margin', 0, 50, default=8)
    floor = require_int(body, 'from_year', 1800, 2100, default=1880)
    ceil = require_int(body, 'through_year', 1800, 2100, default=1970)
    if floor > ceil:
        return {'status': 'needs_review', 'reason': 'reversed_date_filter', 'matches': []}
    grade = grade_for(words)
    if grade is None:
        return {'status': 'needs_review', 'reason': 'unknown_or_multiple_grades', 'matches': []}
    result = list(match_inventory(conn, grade, language, width, margin, floor, ceil))
    result.sort(key=lambda item: (item.distance, -item.confidence, item.language != language, item.reference))
    closest = [item for item in result if result and item.distance == result[0].distance]
    brands = {item.maker for item in closest}
    stamps = {item.mark for item in closest}
    if not result:
        status = 'empty'
    else:
        status = 'needs_review' if len(brands) > 1 and len(stamps) > 1 else 'matches'
    return {'status': status, 'query_grade': grade,
            'matches': [{'evidence_ref': item.reference, 'maker': item.maker, 'model': item.model,
                         'year': item.year, 'grade': item.grade, 'width': item.width, 'source_language': item.language,
                         'matched_term': item.term, 'mark': item.mark, 'revisions': list(item.revisions)} for item in result[:12]]}
