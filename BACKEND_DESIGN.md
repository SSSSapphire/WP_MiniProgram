# WP CHINA 小程序后端设计

> 目标：下个月上线，日访问量 < 1,000，瞬时并发低。先保证内容可维护、读取稳定、后续能平滑接入正式版，不引入不必要的服务器运维。

## 1. 结论

采用 **微信云开发 CloudBase**：

- 小程序原生 `wx.cloud`，不需要单独域名、备案和 HTTPS 证书。
- 云数据库存场馆、赛事、合作伙伴、管理员与导入记录。
- 云存储放封面、宣传图、二维码；自动走 CDN。
- 云函数负责写操作、权限校验、年度赛程导入和内容聚合。
- 排名、纪录等大体积静态数据继续由构建脚本生成，放云存储/CDN，不塞进云数据库。

不建议现在自建 Node + MySQL：1,000 DAU 的规模用不上，反而增加服务器、证书、备份、监控和值班成本。CloudBase 的免费/基础套餐足够起步，后续要迁移也有标准 JSON 导出。

## 2. 总体结构

```
微信小程序
  ├─ 启动时 GET content（云函数 content.get）
  │    └─ 返回 venues / events / partners / version
  ├─ 本地缓存（wx.setStorage，5 分钟 TTL）
  ├─ 图片 CDN（云存储 fileID）
  └─ 管理后台（同一小程序 admin 页，仅管理员 openid 可见）
       ├─ 保存/删除场馆、赛事、合作伙伴
       ├─ 上传图片到云存储
       └─ 上传年度赛程 JSON → 云函数 schedule.import

云开发
  ├─ 云数据库：venues / events / partners / admins / import_jobs / settings
  ├─ 云存储：venue covers、partner covers、event covers、QR
  └─ 云函数：content.get / admin.save / admin.delete / admin.importSchedule / admin.uploadToken
```

## 3. 数据集合

### `venues`

```json
{
  "_id": "nanchang-binchen",
  "name": "南昌斌辰",
  "en": "NANCHANG BINCHEN",
  "city": "南昌",
  "province": "江西",
  "district": "青山湖区",
  "address": "江西省南昌市青山湖区洪都中大道鸿雁电子市场 H 区 H 栋",
  "lat": 28.666562,
  "lng": 115.927223,
  "tag": "WP 联盟俱乐部",
  "club": "WP CHINA 联盟俱乐部",
  "intro": ["..."],
  "wechat": "h1076983407",
  "phone": "",
  "cover": "cloud://.../venues/nanchang-binchen.jpg",
  "portrait": "cloud://.../venues/nanchang-binchen-portrait.jpg",
  "images": ["cloud://.../venues/nanchang-binchen-2.jpg"],
  "qr": "cloud://.../qr/wpchina.png",
  "annualMeets": 2,
  "historyMeets": 7,
  "stats": [
    { "value": "20", "label": "2026 参赛人次" },
    { "value": "2", "label": "2026 承办场次" },
    { "value": "7", "label": "历年承办场次" }
  ],
  "updatedAt": "2026-12-03T10:00:00.000Z"
}
```

索引：`city`、`updatedAt`。

### `events`

```json
{
  "_id": "2026-12-06-urumqi",
  "name": "新疆乌鲁木齐力场健身力量举赛",
  "date": "2026-12-06",
  "year": "2026",
  "month": "12",
  "status": "未开始",
  "upcoming": true,
  "registrationDeadline": "2026-11-15",
  "limit": 48,
  "venueId": "urumqi-smt",
  "venueName": "乌鲁木齐力场健身",
  "venueAddress": "...",
  "cover": "cloud://.../events/urumqi.jpg",
  "lifters": 48,
  "scored": 0,
  "intro": "...",
  "prize": "各级别前三名奖杯/奖牌/证书；全场 Wilks 2020 冠军奖品；完赛证书。",
  "results": [],
  "updatedAt": "..."
}
```

索引：`date`、`year`、`status`、`venueId`。  
`results` 只存展示所需字段；历史赛事结果由构建脚本生成静态 JSON，避免单文档过大。

### `partners`

```json
{
  "_id": "a7",
  "no": "01",
  "name": "A7 中国",
  "en": "A7 CHINA",
  "field": "WP CHINA PARTNER",
  "note": "...",
  "cover": "cloud://.../partners/a7.jpg",
  "images": ["cloud://.../partners/a7-product.jpg"],
  "intro": ["...", "..."],
  "contactName": "",
  "contactPhone": "",
  "contactWechat": "",
  "contactLink": "",
  "updatedAt": "..."
}
```

索引：`no`、`updatedAt`。

### 其他集合

- `admins`：`openid`、`name`、`role`（admin/editor）、`enabled`。
- `import_jobs`：`year`、`operator`、`fileName`、`total`、`created`、`updated`、`errors`、`createdAt`。
- `settings`：单文档，`contentVersion`、`currentSeason`、`maintenanceMessage`。

## 4. 云函数接口

### 公共读取

`content.get`

```js
// request
{ version?: "2026-12-03T10:00:00Z" }
// response
{
  version: "...",
  venues: [...],
  events: [...],
  partners: [...]
}
```

- 每次启动只请求一次；提供 `version` 时，未变化返回 `{ notModified: true }`。
- 读操作不校验 openid，允许未登录用户浏览。
- 云函数内做字段裁剪，不返回管理员字段。

### 管理写入

`admin.save`

```js
{ type: "venue" | "event" | "partner", id, data }
```

`admin.delete`

```js
{ type: "venue" | "event" | "partner", id }
```

`admin.importSchedule`

```js
{ year: 2027, fileName: "2027-schedule.json", events: [...] }
```

`admin.uploadAsset`

```js
{ kind: "cover" | "gallery" | "qr", ext: "jpg" }
// 返回 cloud storage 上传参数/路径，客户端直传
```

所有管理函数先执行：

```js
const { OPENID } = cloud.getWXContext()
const admin = await db.collection('admins').where({ openid: OPENID, enabled: true }).get()
if (!admin.data.length) throw new Error('NO_PERMISSION')
```

**不要**把后台密码放在小程序代码里；当前本地版密码只用于演示，正式版必须删掉。

## 5. 年度赛程上传

后台选择 JSON 文件，客户端读取后调用 `admin.importSchedule`。格式：

```json
{
  "year": 2027,
  "events": [
    {
      "name": "云南首届 WP 公开赛",
      "date": "2027-01-10",
      "status": "未开始",
      "registrationDeadline": "2026-12-20",
      "limit": 48,
      "venueId": "",
      "venueName": "云南 · 宜良",
      "venueAddress": "云南省昆明市宜良县",
      "cover": "",
      "intro": "..."
    }
  ]
}
```

服务端校验：

1. `year` 与每条 `date` 的年份一致；
2. `date` 为 `YYYY-MM-DD` 且真实存在；
3. `name` 必填，长度 ≤ 80；
4. `venueId` 必须存在，或允许为空并在页面显示“场馆待公布”；
5. `limit` 为非负整数；
6. 相同 `date + venueName + name` 视为重复，更新而非新增；
7. 写入 `import_jobs`，返回成功/失败明细。

赛前 21 天报名规则在前端展示层计算，服务端只存 `registrationDeadline`，避免时区/时钟问题。

## 6. 缓存与流量

按 1,000 DAU、每人 8 次页面访问估算：

- 内容读取：每天约 1,000 次 `content.get`，不是每页一次；
- 云函数调用：约 1,000～2,000 次/天；
- 数据库读：每次 `content.get` 3 次集合查询，约 3,000 次/天；
- 图片：封面 + 宣传图约 100～200 MB，CDN 缓存后回源很少；
- 并发：瞬时 < 10，云函数默认并发足够。

客户端缓存策略：

```js
// 启动
const cache = wx.getStorageSync('wp_content_v1')
if (cache && Date.now() - cache.savedAt < 5 * 60 * 1000) {
  use(cache.data)
}
// 后台刷新，失败继续用旧缓存
```

- 榜单/纪录数据：构建时生成 JSON，上传云存储；客户端按 `version` 拉取，长期缓存。
- 图片：上传时生成 2 个尺寸（列表 640px、详情 1280px），列表用 CDN 参数压缩。
- 不在页面 `onShow` 里重复全量拉取；只拉 `contentVersion`。

## 7. 权限与安全

| 角色 | 权限 |
|---|---|
| 游客 | 读取公开内容、图片 |
| 体验成员 | 同上（仅体验版） |
| editor | 编辑场馆/赛事/合作伙伴，上传图片 |
| admin | 以上 + 删除 + 导入赛程 + 管理成员 |

- 管理页入口不靠“隐藏 URL”，靠 openid 白名单；非管理员即使进入也调不动云函数。
- 图片上传只允许 jpg/png/webp，限制 5 MB；服务端校验 MIME 和扩展名。
- 所有写操作写 `audit_logs`：openid、action、targetId、before/after 摘要、时间。
- 备份：每天定时云函数导出 `venues/events/partners` JSON 到云存储，保留 30 天。
- 联系人和微信号属于个人信息，后台只对管理员可见；提供删除渠道。

## 8. 与当前代码的接入方式

当前页面通过 `utils/store.js` 读取本地数据和本地覆盖。正式接入时保留同一套字段，增加适配层：

```
utils/dataSource.js
  getVenues()/getEvents()/getPartners()
    ├─ USE_CLOUD=false → 现有本地 store（离线兜底）
    └─ USE_CLOUD=true  → 云函数 content.get + 缓存
```

迁移顺序：

1. 建云环境，导入当前 14 个场馆、16 场 2026 赛事、5 个合作伙伴；
2. 部署 `content.get`，页面只读切云，保留本地 fallback；
3. 管理后台写入切云，删除客户端密码；
4. 年度赛程导入上线；
5. 体验版验证 3 天，再提审正式版。

## 9. 上线检查清单

- [ ] 云环境 ID 写入 `miniprogram/config.js`，不提交密钥
- [ ] `admins` 只保留 `axlpig`、`Methano1` 和运营负责人 openid
- [ ] 关闭客户端明文密码入口
- [ ] 场馆/赛事/合作伙伴字段与当前页面一致
- [ ] 14 个场馆封面、5 个合作伙伴图、二维码已上传云存储
- [ ] 年度赛程导入成功并抽查 3 场
- [ ] 断网/云函数失败时显示本地缓存
- [ ] 体验版扫码验证地图、拨号、微信复制、分享
- [ ] 备份任务和导入日志可查
- [ ] 隐私协议、用户信息收集说明更新

## 10. 成本与运维

- 1,000 DAU、低并发属于 CloudBase 免费/基础套餐范围；主要成本是云存储和 CDN，预计每月几元到几十元。
- 无需服务器、负载均衡、SSL；云函数按调用计费。
- 监控：云开发控制台看调用失败率、数据库慢查询、存储用量；每周导出备份。
- 若未来日活超过 1 万，再把 `content.get` 前置 CDN 缓存或迁移到自建 API；数据模型不变。
