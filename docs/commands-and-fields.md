# 请求字段和参照关系

- `catalog` 读取 maker, model, decade，关联 无外部记录。示例请求 `{"ref": "pen-1908", "maker": "恒墨", "model": "No.4", "decade": 1908}`。
- `nib` 读取 catalog_key, grade, width，关联 catalogs。示例请求 `{"ref": "nib-1908", "catalog_key": "pen-1908", "grade": "F", "width": 45, "catalogs": "pen-1908"}`。
- `translation` 读取 nib_key, language, term, approved，关联 nibs。示例请求 `{"ref": "tr-1908", "nib_key": "nib-1908", "language": "de", "term": "fein", "approved": true, "nibs": "nib-1908"}`。
- `query` 读取 translation_key, buyer, year，关联 translations。示例请求 `{"ref": "ask-1908", "translation_key": "tr-1908", "buyer": "沐藏", "year": 2026, "translations": "tr-1908"}`。
- `appraisal` 读取 query_key, evidence, confidence，关联 queries。示例请求 `{"ref": "app-1908", "query_key": "ask-1908", "evidence": "刻痕照片", "confidence": 94, "queries": "ask-1908"}`。
