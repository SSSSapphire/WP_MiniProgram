# WP CHINA 小程序上线配置流程

**版本**：v1.0  
**适用项目**：WorldPowerlifting China 小程序  
**AppID**：`wxc8420e67843665a8`  
**建议首发版本**：`1.0.1`  
**目标上线时间**：2027 年 1 月  
**规模假设**：日访问 1,000 以内，瞬时并发不高

> 本文是“从当前代码到正式上线”的执行手册。后端数据模型和日常维护细节见 [BACKEND_SETUP.md](BACKEND_SETUP.md)，OPL 同步规则见 [SYNC_DESIGN.md](SYNC_DESIGN.md)。

---

## 0. 上线前先确认的三件事

1. **代码冻结**
   - 当前功能开发停止，只修上线阻塞问题。
   - 打 Git tag：`git tag v1.0.1-rc1 && git push origin v1.0.1-rc1`。
   - 保留当前可回滚的体验版。

2. **账号权限**
   - 微信公众平台管理员账号可用。
   - 开发者工具登录的微信号有开发权限。
   - 云开发环境创建者与小程序管理员一致，或已授权。
   - 体验成员 `axlpig`、`Methano1` 已在后台添加。

3. **当前状态**
   - 小程序前端功能完成，主包约 2 MB 以内。
   - 数据管理后台目前写本机缓存，**不能跨设备同步**。
   - 正式上线前必须完成云开发接入，或明确接受“单机管理”的限制。
   - 全国纪录当前展示 WP China 官方表；OPL 全量重算尚未执行，首发可以先按官方表上线。

---

## 1. 代码预检

在项目根目录执行：

```powershell
$env:PYTHONPATH="$PWD\.vendor"
python scripts/check_wxml.py
python scripts/check_project.py

$node="C:\Users\amd9600\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
Get-ChildItem miniprogram -Recurse -Filter *.js | ForEach-Object { & $node --check $_.FullName }
```

然后：

1. 微信开发者工具打开项目，确认 AppID 为 `wxc8420e67843665a8`。
2. 点击「编译」，确认无报错。
3. 点击「预览」，用 iPhone 和 Android 各扫一次二维码。
4. 检查主包和预览包大小，确认低于 2 MB。
5. 检查 `project.private.config.json` 没有被提交。

当前基准：

- 主包：约 1,997,293 字节
- 预览编译：约 1,834,573 字节
- 导入包：约 1.22 MB

---

## 2. 微信公众平台基础配置

登录 [微信公众平台](https://mp.weixin.qq.com)。

### 2.1 基本信息

进入 **设置 → 基本设置**：

- 小程序名称：`WorldPowerlifting China` 或已认证名称
- 头像：使用 WP 官方标识，确认授权
- 简介：世界力量举场馆、赛事、排名与纪录查询
- 服务类目：体育 → 体育赛事/体育场馆（以实际可选项为准）
- 小程序备案：按页面提示完成备案，未备案会影响发布

### 2.2 成员管理

进入 **管理 → 成员管理**：

- 开发者：项目开发人员
- 体验成员：`axlpig`、`Methano1`
- 管理员：至少保留两个可登录账号，避免单人失联

### 2.3 隐私保护指引

进入 **设置 → 服务内容声明 → 用户隐私保护指引**，声明实际使用的接口：

- 位置信息：`wx.getLocation`、`wx.openLocation`（场馆导航）
- 相册/相机：`wx.chooseMedia`（后台封面与宣传图）
- 文件选择：`wx.chooseMessageFile`（年度赛程 JSON）
- 剪切板：`wx.setClipboardData`（复制微信号、官方链接）
- 拨打电话：`wx.makePhoneCall`
- 图片预览/保存：`wx.previewImage`、`wx.saveFile`
- 分享：`onShareAppMessage`

不要声明未使用的权限；上线后新增接口要同步更新指引。

### 2.4 开发设置

进入 **开发 → 开发管理 → 开发设置**：

- 记录 AppID；AppSecret 不要写入代码或 Git。
- 如果后续使用 `web-view` 打开 WP 官网，需要配置业务域名。
- 当前数据与图片全部在小程序包内或云存储，不依赖外部服务器域名。

---

## 3. 云开发环境配置

详细字段与集合设计见 [BACKEND_SETUP.md](BACKEND_SETUP.md)，这里只列上线顺序。

### 3.1 创建环境

1. 开发者工具 → 云开发 → 新建环境 `wpchina-prod`。
2. 如有测试环境，另建 `wpchina-staging`，不要混用。
3. 在 `miniprogram/app.js` 初始化：

```js
App({
  onLaunch() {
    wx.cloud.init({
      env: 'wpchina-prod',
      traceUser: true
    });
  }
});
```

### 3.2 创建集合与索引

必须创建：

```text
venues
events
partners
records
admins
import_jobs
settings
audit_logs
```

索引：

- `venues.id` 唯一
- `events.id` 唯一；`events.date` 普通
- `events.year + month` 组合
- `partners.id` 唯一
- `records.sex + classKey + division + ageGroup` 组合
- `admins.openid` 唯一

### 3.3 安全规则

- 小程序端只读，禁止直接写数据库。
- 所有写操作走云函数 `adminSave`。
- `admins`、`audit_logs`、`settings` 不对小程序端开放读。
- 管理员校验使用 `cloud.getWXContext().OPENID`，不要用前端传入的 openid。

### 3.4 管理员初始化

1. 新建云函数 `adminCheck`。
2. 在小程序里调用一次，拿到自己的 openid。
3. 在 `admins` 集合插入：

```json
{
  "openid": "你的 openid",
  "name": "管理员",
  "role": "owner",
  "enabled": true,
  "createdAt": "2027-01-01T00:00:00.000Z"
}
```

4. 删除前端演示密码 `WPCHINA2026`，或改为仅本地调试可用。

### 3.5 导入数据

按以下顺序导入：

1. `venues`
2. `events`
3. `partners`
4. `records`
5. `settings`

要求：

- 使用固定 `id`，重复导入用 upsert。
- 图片改为云存储 `cloud://` 地址。
- 导入后抽查 3 个场馆、3 场赛事、5 条纪录。
- 记录导入数量到 `import_jobs`。

### 3.6 替换本地存储

将 `miniprogram/utils/store.js` 中的：

- `getVenues/getEvents/getPartners/getRecords` → 云函数读
- `saveVenue/saveEvent/savePartner/delete*` → `adminSave`
- `getUpcoming` → 云函数 `getEvents` 的 upcoming 查询

页面层不需要改；保持返回结构不变。

---

## 4. 云函数上线

建议函数：

| 函数 | 作用 | 超时 | 内存 |
|---|---|---:|---:|
| `getHome` | 首页统计 | 5s | 256MB |
| `getVenues` | 场馆列表/详情 | 5s | 256MB |
| `getEvents` | 赛事/历史 | 5s | 256MB |
| `getRecords` | 纪录 | 5s | 256MB |
| `getPartners` | 合作伙伴 | 5s | 256MB |
| `adminSave` | 后台写操作 | 10s | 256MB |
| `syncOpl` | OPL 同步 | 60s | 512MB |

环境变量：

```text
WPCHINA_ENV=prod
OPL_CSV_URL=<OPL 下载地址>
RECORDS_ACTIVE_VERSION=2027-01
ADMIN_BOOTSTRAP_OPENID=<管理员 openid>
```

注意：

- 不在代码中硬编码 AppSecret、数据库密码。
- `syncOpl` 建议配置定时触发器，每周一 03:15。
- 首次同步先写 staging，人工审核后再切换版本。

---

## 5. OPL 数据同步

详见 [SYNC_DESIGN.md](SYNC_DESIGN.md)。

首发前至少完成一次手动验证：

```bash
python scripts/sync_opl.py \
  --csv openpowerlifting-latest.zip \
  --out national-records.json \
  --audit national-records-audit.json
```

检查：

- 截止日期是否为 `2019-08-22` 之后
- 中国选手海外成绩是否纳入
- 外籍选手是否只保留中国馆赛/地区赛
- 审计文件是否有未处理国籍
- 候选纪录数量是否合理

首发策略：

- 若审核未完成，继续展示 WP China 官方纪录表。
- 不要为了“看起来完整”把未审核数据直接发布。

---

## 6. 真机验收

至少两台设备：

- iPhone 全面屏（灵动岛）
- Android 全面屏
- 微信最新版，另测一个稍旧版本

逐项检查：

- [ ] 启动无白屏，首页场馆两列
- [ ] 场馆详情顶部图片完整，无顶部调暗带
- [ ] 赛事详情与场馆详情头图风格一致
- [ ] 地图定位、导航、拨号可用
- [ ] 微信二维码可预览、可长按识别
- [ ] 排名全部/男子/女子、全部级别/单级别可切换
- [ ] 搜索选手、级别、赛事可用
- [ ] 纪录项目/年龄组切换、120+/100+ 可见
- [ ] 历史赛事年份/月份筛选
- [ ] 后台登录、编辑、删除、图片上传
- [ ] 年度赛程 JSON 导入与覆盖
- [ ] 分享卡片标题、图片正常
- [ ] 断网、弱网有合理提示
- [ ] 隐私授权弹窗文案正确

记录问题到表格：设备、微信版本、页面、复现步骤、截图。

---

## 7. 上传、体验版、审核

### 7.1 上传开发版本

微信开发者工具 → 上传：

- 版本号：`1.0.1`
- 项目备注：`上线首发：场馆/赛事/排名/纪录/后台`

或命令行：

```powershell
& "C:\Program Files (x86)\Tencent\微信web开发者工具\cli.bat" upload `
  --project "C:\Users\amd9600\Desktop\workspace\MiniProgram_WP" `
  -v "1.0.1" `
  -d "上线首发：场馆/赛事/排名/纪录/后台"
```

### 7.2 设为体验版

1. 公众平台 → 管理 → 版本管理 → 开发版本。
2. 找到 `1.0.1`，点击「选为体验版」。
3. 生成体验版二维码。
4. 发给 `axlpig`、`Methano1`，确认两人能打开。
5. 用体验版完成第 6 节验收。

### 7.3 提交审核

1. 版本管理 → 开发版本 → 提交审核。
2. 填写功能页面、测试账号（如后台需要）。
3. 确认服务类目、隐私指引、备案状态。
4. 审核通常 1–3 个工作日；被拒后按意见修改，不要重复提交相同包。

### 7.4 发布

审核通过后：

1. 版本管理 → 审核版本 → 发布。
2. 可选分阶段发布；首发建议全量，便于快速回滚。
3. 发布后 30 分钟内用真机走一遍首页、详情、排名、纪录。

---

## 8. 回滚与应急

### 小程序回滚

- 公众平台 → 版本管理 → 线上版本 → 回退到上一版本。
- 保留上一版体验版二维码，便于快速验证。

### 数据回滚

- CloudBase 数据库导出备份。
- `records` 使用版本号，回滚只改 `settings.activeRecordsVersion`。
- 赛事/场馆修改保留 `updatedAt` 和 `audit_logs`。

### 紧急开关

在 `settings` 增加：

```json
{ "key": "maintenance", "value": false }
```

异常时可关闭报名/后台写入，保留只读浏览。

---

## 9. 上线后维护节奏

| 周期 | 事项 |
|---|---|
| 每日 | 云函数错误率、数据库读写、导入任务、后台操作日志 |
| 每周 | OPL 同步结果、新增赛事/场馆、图片缺失 |
| 每月 | 数据库备份、纪录复核、云存储清理、体验成员检查 |
| 每季度 | 隐私指引/类目复查、性能与包体积检查 |
| 每年 | Rulebook、级别表、年度赛程、备案与认证续期 |

日访问 1,000 以内，CloudBase 基础套餐足够；当日访问稳定超过 1 万再评估独立后端。

---

## 10. 上线检查表

### 代码与包

- [ ] 静态检查通过
- [ ] 真机验收通过
- [ ] 主包 < 2 MB
- [ ] Git tag 已打
- [ ] 无 AppSecret/私密配置入库

### 微信后台

- [ ] 基本信息、头像、简介、类目
- [ ] 小程序备案
- [ ] 隐私保护指引
- [ ] 开发成员、体验成员
- [ ] 体验版二维码可用

### 云开发

- [ ] 生产环境已创建
- [ ] 集合与索引
- [ ] 安全规则
- [ ] 管理员 openid
- [ ] 演示密码已移除
- [ ] 数据导入并抽查
- [ ] 云函数与定时触发器
- [ ] 数据库备份

### 数据

- [ ] 场馆 14 / 赛事 16 / 历史 115 / 选手 1,925
- [ ] 纪录来源与标准值标记
- [ ] OPL 同步审计
- [ ] 图片版权确认

### 发布

- [ ] 上传 `1.0.1`
- [ ] 体验版验收
- [ ] 提交审核
- [ ] 审核通过并发布
- [ ] 发布后 30 分钟巡检
- [ ] 回滚方案已演练

---

## 11. 建议时间表

| 时间 | 动作 |
|---|---|
| D-7 | 代码冻结、静态检查、打 tag |
| D-6 | 创建 CloudBase 生产环境、集合与索引 |
| D-5 | 导入数据、配置管理员、替换 store |
| D-4 | 云函数、OPL 同步、后台联调 |
| D-3 | iPhone/Android 真机验收 |
| D-2 | 上传 `1.0.1`、设体验版、成员验收 |
| D-1 | 提交审核、准备发布说明 |
| D0 | 审核通过后发布、30 分钟巡检 |
| D+1 | 看错误率、用户反馈、数据一致性 |
| D+7 | 第一次周维护、备份、复盘 |

---

## 12. 需要我继续协助的

我可以继续做：

- 生成 CloudBase 初始化脚本和集合 JSON；
- 把 `utils/store.js` 改造成云函数调用层；
- 准备审核用的功能说明和测试账号说明；
- 生成发布检查表的可打印版本。

当前无法代你登录微信公众平台或创建云环境，这两步需要管理员账号完成。
