# 后端配置与维护手册

本文是上线前可直接执行的操作手册。设计目标：**日访问 1,000 以内、瞬时并发不高**，先保证稳定和可维护，不引入不必要的服务。

相关文档：

- [BACKEND_DESIGN.md](BACKEND_DESIGN.md)：数据模型、接口、缓存与安全设计
- [SYNC_DESIGN.md](SYNC_DESIGN.md)：OpenPowerlifting 同步、全国纪录规则、版本发布与回滚
- [scripts/sync_opl.py](scripts/sync_opl.py)：可执行的 OPL 过滤与候选纪录生成脚本

---

## 1. 推荐架构

使用**微信云开发 CloudBase**：

```text
小程序
  ├─ 读：云函数 getHome / getVenues / getEvents / getRecords
  ├─ 写：云函数 adminSave（校验管理员 openid）
  └─ 定时：云函数 syncOpl（每周一次）
        ↓
CloudBase 数据库
  ├─ venues
  ├─ events
  ├─ partners
  ├─ records
  ├─ admins
  ├─ import_jobs
  └─ settings
```

选择理由：

- 与小程序同一套账号体系，不需要单独服务器和 HTTPS 域名；
- 日访问 1,000 以内，免费额度或基础套餐足够；
- 数据库、云函数、定时触发器、文件存储、日志都在一个控制台；
- 后续要迁移到自建 API，只需替换 `utils/store.js` 的调用层。

不推荐此阶段上 Kubernetes、独立 MySQL、Redis；访问量不足以抵消运维成本。

---

## 2. 首次配置

### 2.1 开通云开发

1. 微信开发者工具打开项目，确认 AppID 为 `wxc8420e67843665a8`。
2. 点击工具栏「云开发」，创建环境，例如 `wpchina-prod`。
3. 记下环境 ID，填入小程序端 `app.js`：

```js
App({
  globalData: { cloudEnv: 'wpchina-prod' },
  onLaunch() {
    wx.cloud.init({ env: 'wpchina-prod', traceUser: true });
  }
});
```

4. 在云开发控制台 → 设置 → 权限中，确认「所有用户可读，仅创建者可写」的默认策略，再对管理集合收紧。

### 2.2 创建集合

| 集合 | 用途 | 关键字段 |
|---|---|---|
| `venues` | 场馆 | `id,name,en,city,province,district,address,cover,portrait,images,intro,facilities,stats,annualMeets,historyMeets,phone,wechat,qr,lat,lng,tag,club,updatedAt` |
| `events` | 赛事 | `id,name,date,year,month,venueId,venueName,cover,status,limit,registrationDeadline,results,prize,updatedAt` |
| `partners` | 合作伙伴 | `id,no,name,en,field,note,cover,images,intro,contactName,contactPhone,contactWechat,contactLink` |
| `records` | 纪录 | `sex,classKey,division,ageGroup,lift,world,china,source,updatedAt` |
| `admins` | 管理员 | `openid,name,role,enabled,createdAt` |
| `import_jobs` | 导入记录 | `type,year,status,count,error,createdAt` |
| `settings` | 全局配置 | `key,value,updatedAt` |

索引建议：

- `venues.id` 唯一索引
- `events.id` 唯一索引；`events.date` 普通索引
- `events.year + events.month` 组合索引
- `partners.id` 唯一索引
- `records.sex + classKey + division + ageGroup` 组合索引
- `admins.openid` 唯一索引

### 2.3 导入现有数据

当前静态数据在：

- `miniprogram/data/venues.js`
- `miniprogram/data/events.js`
- `miniprogram/data/history.js`
- `miniprogram/data/partners`（实际为 `sponsors.js`）
- `miniprogram/data/records.js`
- `miniprogram/data/rankings.js`

导入方式二选一：

1. 云开发控制台 → 数据库 → 集合 → 导入 JSON；
2. 写一次性云函数 `seedData`，把 JS 导出的对象批量写入。

注意：

- `venues`、`events`、`partners`、`records` 用固定 `id` 作为主键，重复导入时使用 `upsert`，不要重复插入；
- 图片字段保存 `cloud://` 文件 ID 或 HTTPS URL，不要保存开发者工具临时路径；
- 管理员密码不要写入数据库，改用 `admins` 集合的 `openid` 白名单。

### 2.4 管理员鉴权

1. 新建云函数 `adminCheck`：

```js
const cloud = require('wx-server-sdk');
cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV });

exports.main = async () => {
  const { OPENID } = cloud.getWXContext();
  const db = cloud.database();
  const r = await db.collection('admins')
    .where({ openid: OPENID, enabled: true })
    .limit(1)
    .get();
  return { ok: r.data.length > 0, openid: OPENID };
};
```

2. 在 `admins` 集合加入你的 openid。获取方式：在小程序里调用一次 `wx.cloud.callFunction({name:'adminCheck'})`，日志会返回 openid。
3. 所有写接口先调用 `adminCheck`，未通过直接返回 `{code: 403}`。
4. 当前 `WPCHINA2026` 只用于本地演示，上线前删除或改成不可用的演示开关。

### 2.5 云函数接口

建议只暴露 5 个读接口和 1 个写接口：

- `getHome`：返回首页场馆数、赛事数、选手数；
- `getVenues`：支持 `city/region/keyword`；
- `getEvents`：支持 `upcoming/completed/year/month`；
- `getRecords`：支持 `sex/class/division/ageGroup`；
- `getPartners`：返回合作伙伴列表与详情；
- `adminSave`：统一处理场馆/赛事/合作伙伴的新增、修改、删除，内部校验管理员。

云函数返回结构统一：

```json
{ "code": 0, "data": {}, "message": "" }
```

错误码：

- `0` 成功
- `401` 未登录
- `403` 非管理员
- `404` 数据不存在
- `409` 数据冲突
- `500` 服务端错误

### 2.6 图片存储

- 使用云存储目录：`venues/<id>/cover.jpg`、`venues/<id>/gallery/01.jpg`、`partners/<id>/cover.jpg`；
- 上传前压缩：封面 1600×1200 以内、照片 1200×900 以内；
- 单张建议 ≤ 500KB，避免主包和流量膨胀；
- 小程序端展示时使用云文件 ID 或 `getTempFileURL` 转换后的 URL。

---

## 3. OPL 数据同步

### 3.1 手动跑一次

```bash
python scripts/sync_opl.py \
  --csv openpowerlifting-latest.zip \
  --out national-records.json \
  --audit national-records-audit.json
```

规则：

- 只取 `2019-08-22` 及以后；
- 中国国籍选手不限比赛地点；
- 外籍选手仅中国馆赛/地区赛；
- FIBO、亚太、世锦赛、Summit 等不计入全国纪录；
- 国籍无法判断的行写入审计文件，人工确认后才发布。

### 3.2 自动同步

1. 创建云函数 `syncOpl`，Node.js 20 运行时；
2. 在云函数中下载 OPL CSV（或从对象存储读取已下载文件）；
3. 过滤 `Federation=WP-China`，按上述规则生成 `records` 候选；
4. 写入 `records_staging` 集合，不直接写生产表；
5. 校验通过后，用 `settings.activeRecordsVersion` 指向新版本；
6. 保留上一版本，回滚时把指针切回旧版本。

定时触发器：

```json
{
  "triggers": [
    {
      "name": "weeklyOplSync",
      "type": "timer",
      "config": "0 15 3 ? * MON *"
    }
  ]
}
```

即每周一 03:15 执行。首次上线前手动触发一次，确认数据量和审计结果。

### 3.3 发布与回滚

- `records` 不覆盖旧数据，按 `version` 字段保存多版本；
- 小程序只读 `settings.activeRecordsVersion` 对应版本；
- 新版本先写 staging，抽样对比 10 个级别，再切生产；
- 回滚只需改 `settings.activeRecordsVersion`，不需要重新上传小程序。

---

## 4. 日常维护

### 每日

- 看云开发「监控」：云函数错误率、数据库读写、存储流量；
- 看 `import_jobs` 是否有失败记录；
- 检查管理员操作日志（建议在 `adminSave` 中写 `audit_logs`）。

### 每周

- 检查 OPL 同步结果与审计文件；
- 检查新增赛事、场馆是否缺图片或联系方式；
- 备份数据库导出（云开发控制台可导出 JSON）。

### 每月

- 复核全国纪录与世界纪录是否有更新；
- 清理未使用的云存储图片；
- 检查小程序版本与体验版成员。

### 每年

- 更新 RuleBook 版本、级别表和年龄组；
- 重新导入年度赛程；
- 检查域名、隐私协议、类目和备案信息；
- 评估是否需要从 CloudBase 迁移到独立后端（日访问超过 1 万再考虑）。

---

## 5. 上线前检查清单

- [ ] 云环境 ID 已写入 `app.js`，并且测试环境与生产环境分开
- [ ] `admins` 集合已加入管理员 openid，演示密码已移除
- [ ] 场馆、赛事、合作伙伴、纪录数据已导入并抽查
- [ ] 图片全部为云存储或 HTTPS，不包含本地临时路径
- [ ] OPL 同步手动跑通，审计文件无未处理异常
- [ ] 云函数超时、内存、并发配置合理（建议 256MB / 10s）
- [ ] 数据库权限不是“所有用户可写”
- [ ] 小程序隐私保护指引、用户协议、类目已配置
- [ ] 体验版二维码已生成，`axlpig`、`Methano1` 已加入体验成员
- [ ] 保留上一版小程序代码与数据库备份

---

## 6. 当前状态说明

- 当前 `数据管理 / ADMIN` 写入的是 `wx.setStorageSync` 本机缓存，只适合内容校对和演示，**不能跨设备同步**。
- 正式上线时，把 `miniprogram/utils/store.js` 中的读写替换为云函数调用，页面层不需要改。
- 全国纪录当前仍展示 WP China 官方表；`scripts/sync_opl.py` 已实现新规则，首次全量 OPL 同步后按版本切换。
