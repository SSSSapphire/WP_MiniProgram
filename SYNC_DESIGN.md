# OPL 数据同步方案

小程序上线后，比赛与纪录的主数据源为 OpenPowerlifting（OPL）。
本方案把「下载源数据 → 过滤赛事 → 计算排名/纪录 → 校验 → 发布 → 小程序读取」拆成可重跑的任务。

## 1. 上线范围

| 数据 | 来源 | 更新 | 当前状态 |
|---|---|---|---|
| 场馆 | WP China 官网 + 后台维护 | 人工 | 14 个真实场馆 |
| 2026/2027 赛程 | WP China 公告 + 后台导入 | 人工/赛事后 | 16 场 + 4 场未开始 |
| 比赛成绩 | OPL WP-China / WP / Summit / APO | 每周 | 已抓取 115 场、3,047 条有效成绩 |
| 世界纪录 | worldpowerlifting.com | 每周 | 64 项 |
| 全国纪录 | WP China 官方纪录表 | 官方发布后 | 64 项；日期已用 OPL 可匹配项补齐 |
| 排名 | 本站按 Wilks 2020 计算 | 随成绩 | 1,925 名选手 |

> 全国纪录的正式重算使用 `scripts/sync_opl.py`。当前小程序内置的全国纪录值仍以 WP China 官方表为准，原因是官方表没有比赛日期/地点字段，且 OPL 全量 CSV 的首次下载尚未完成。同步任务首次跑通后，以 `national-records.json` 的结果替换 China 单元格，并保留官方表作为回滚快照。

## 2. 全国纪录资格规则

`scripts/sync_opl.py` 已实现以下规则，并输出审计原因：

1. **时间**：只取 `2019-08-22`（2019 FIBO）及之后的成绩。
2. **中国国籍**：`Country = CHN`，无论比赛在哪个国家，均可计入全国纪录。
3. **外籍选手**：
   - 只允许其在**中国境内**参加的 **WP China 馆赛/地区赛**计入；
   - `FIBO`、`Asia Pacific`、`World Championship`、`Summit`、`International` 等不计入；
   - 无法判断国籍的行保留 `nationality-unknown-review`，进入后台审核，不自动发布。
4. 只接受三项完整成绩；单项/失败试举不参与总成绩纪录，但可用于单项纪录候选。

## 3. 同步流水线

```
OPL latest CSV (约 163MB / 400 万行)
        │
        ▼
[1] 下载 + ETag/Last-Modified + SHA256
        │
        ▼
[2] 过滤 Federation ∈ {WP, WP-China}
        │
        ▼
[3] 过滤日期/国籍/赛事类型（全国纪录规则）
        │
        ▼
[4] 计算：
      · 国家纪录：sex × division × class × lift
      · 排名：athlete × class × scope（best Wilks 2020）
        │
        ▼
[5] 暂存 national-records.json / rankings.json + audit.json
        │
        ▼
[6] 校验：数量、空值、最大重量、日期格式、重复键
        │
        ▼
[7] 写入 CloudBase 存储的新版本目录，更新 settings/current_version
        │
        ▼
[8] 清除 CDN/云函数缓存；小程序下次冷启动读取新版本
```

### 任务频率

- 每周一 03:15（Asia/Shanghai）跑一次，避开白天流量。
- 每月 1 日 03:30 跑一次全量校验（与上周结果比对，异常告警）。
- 赛事结束后可手动触发一次，不等周任务。

### 运行方式

```bash
# 本地/服务器（推荐，磁盘和内存更充裕）
python scripts/sync_opl.py --download \
  --out .tmp/opl/national-records.json \
  --audit .tmp/opl/national-audit.json

# 已有 CSV 时
python scripts/sync_opl.py --input /data/openpowerlifting.csv \
  --out .tmp/opl/national-records.json
```

产物：

- `national-records.json`：按 `division/sex/class/lift` 的纪录候选，含 `date/meet/meet_country/eligibility/source`。
- `national-audit.json`：总行数、合格行数、排除原因分布、赛事类型分布。

## 4. CloudBase 结构

```
wpchina-prod/
  data/
    v2026.12.04/
      venues.json
      events.json
      records.json
      rankings.json
      meta.json
    current.json          # { "version": "v2026.12.04", "publishedAt": "..." }
  imports/
    yr-2027.json          # 后台年度赛程导入
  audit/
    2026-12-04.json
```

- 小程序只读 `current.json`，拿版本号后拉取对应 JSON；不直接读 OPL。
- 发布用「新目录 + 原子切换 current.json」，失败不覆盖旧版本。
- 保留最近 3 个版本用于回滚。

## 5. 云函数

| 函数 | 触发 | 职责 |
|---|---|---|
| `syncOpl` | 定时/手动 | 下载、过滤、调用计算、写暂存 |
| `publishData` | 管理员 | 校验暂存并切换 `current.json` |
| `adminApi` | 小程序后台 | 场馆/赛事/合作伙伴增删改，写审计日志 |
| `importSchedule` | 管理员 | 年度赛程 JSON 校验与入库 |

`syncOpl` 建议放在 **腾讯云函数 SCF**（内存 1GB、超时 900s），不要放在小程序云函数默认 512MB/20s 规格里。
下载与解压可以在同函数内完成，也可以由独立服务器跑完后上传到 COS，再由函数发布。

## 6. 环境变量与密钥

| 变量 | 用途 |
|---|---|
| `OPL_CSV_URL` | 默认 OPL latest zip |
| `COS_BUCKET` / `COS_REGION` | 暂存与发布目录 |
| `DATA_ENV` | `staging` / `production` |
| `SYNC_TOKEN` | 手动触发鉴权（只放云函数环境变量） |
| `ADMIN_OPENIDS` | 后台管理员白名单 |

不要把 AppSecret、COS SecretKey 写入小程序代码或仓库。小程序侧只保留 AppID。

## 7. 上线前检查

- [ ] 首次全量同步完成，`national-audit.json` 无异常国籍/日期。
- [ ] 全国纪录抽样核对：62/69/77/85/94/105/120/120+、女子 48–100+。
- [ ] 排名抽样核对：Wilks 2020 分数、同名合并、APO/Summit 计入但不算全国纪录。
- [ ] 新版本 `current.json` 切换后，排行榜/纪录/赛事三页冷启动正常。
- [ ] 回滚演练：切回上一版本，确认页面恢复。
- [ ] 监控：同步失败、CSV 校验失败、纪录数量突变 >10% 告警。

## 8. 当前上线策略

1. 先发布当前内置数据（115 场 / 3,047 条 / 1,925 人），不等全量 OPL。
2. 上线后第一周完成首次全量同步；全国纪录先展示官方表 + 已补日期，待同步结果通过审核后替换。
3. 比赛成绩每周增量；全国纪录每月复核。
4. 后台仍可手工修正场馆、赛事、合作伙伴；写入审计日志，不直接改 OPL 源数据。
