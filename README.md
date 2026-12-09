# 笔译 · 进口古董钢笔尖跨语检索

进口老钢笔笔尖规格与术语译本 → 附年代与刻痕来源的相同规格候选

## 工作台命令

| 操作 | HTTP / CLI 命令 | 主输入 | 结果字段 |
|---|---|---|---|
| 钢笔目录 | `catalog` | maker, model, decade | rank, score |
| 笔尖规格 | `nib` | catalog_key, grade, width | rank, score |
| 术语译本 | `translation` | nib_key, language, term, approved | rank, score |
| 古董询价 | `query` | translation_key, buyer, year | rank, score |
| 鉴定回执 | `appraisal` | query_key, evidence, confidence | rank, score |

首次启动需要 Python 3.11.2，无需安装依赖。数据库默认写到 `data/service.sqlite3`。

```sh
python3 -m app seed
python3 -m app demo
python3 -m app commands --role operator
python3 -m app call inspect-appraisal --body '{"ref": "app-1908"}' 
python3 -m unittest
pytest -q
docker compose up -d --build --wait
```

HTTP 的 `POST /session` 接收 `role` 与 `password`，业务指令由 `POST /commands/<命令>` 执行。观测、操作、管理角色的本地开发密码依次为 `viewer-demo`、`operator-demo`、`admin-demo`。

每个业务命令都有 `inspect-`、`history-`、`withdraw-` 和 `list-` 对应入口。首次登记使用 0 版；更新携带 `expected_revision`。查询会逐层核对发布或撤回记录。只有管理角色可撤回记录，历史读取限于操作和管理角色。

运行说明见 [HTTP 命令](docs/http.md)、[持久化](docs/persistence.md)、[业务操作](docs/workflow.md)。采用 MIT 许可证。


## 在线接口

按语言对照表归并笔尖级别，并结合笔迹实测允差、目录年代、刻痕证据和批准译本排序。最近候选在厂商和刻痕证据上冲突时保留多项供人工鉴定。询价单按款归并：每款只附一张带来源修订号的照片，同款多张同图回执不会挤掉别款；重复查询由代际缓存加速，任何登记或撤回都会使其失效。

```sh
python3 -m app call find-imported-nibs --body '{"term": "fine", "language": "en", "width_hundredths": 44}'
```

确认数据的在线传播时，查询 `inspect-appraisal` 可读取持久化回执。
