# 业务操作路径

进口老钢笔笔尖规格与术语译本 → 附年代与刻痕来源的相同规格候选

| 接续来源 | 操作 | 可核验结果 |
|---|---|---|
| 上游登记 | `catalog` | `{"rank": 1, "score": 86}` |
| catalogs | `nib` | `{"rank": 1, "score": 93}` |
| nibs | `translation` | `{"rank": 1, "score": 96}` |
| translations | `query` | `{"rank": 1, "score": 88}` |
| queries | `appraisal` | `{"rank": 1, "score": 94}` |

先执行 `python3 -m app demo`。示例会在临时数据库内重放当前结果、传入脏输入、撤回源记录、重新读取下游结果。`fixtures/desk.json` 可作为真实输入格式示例。
