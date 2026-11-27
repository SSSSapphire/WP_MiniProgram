# WP China 小程序 Git 上传协议

版本：1.0  
适用：`MiniProgram_WP` 源码仓库  
当前状态：本地仓库已初始化，默认分支 `main`，尚未绑定远程地址。

---

## 1. 仓库边界

### 进入 Git 的内容

- `miniprogram/`：小程序源码、页面、组件、数据、图片和二维码
- `project.config.json`：微信开发者工具项目配置
- `scripts/`：数据抓取、资源生成、静态检查脚本
- `assets/_candidates/`、`assets/_real/`：生成资源所用的源素材
- `design-preview/`：README 使用的界面截图
- `README.md`、`GIT_UPLOAD_PROTOCOL.md`、`.gitignore`、`.gitattributes`
- `WP-RULES-1-JAN-2026-PDF.pdf`：规则书来源文件

### 不进入 Git 的内容

以下内容已由 `.gitignore` 排除：

- `.tmp/`：开发过程缓存、DevTools 自动化脚本、抓取原始页面
- `.vendor/`：本地 Python 依赖
- `project.private.config.json`：开发者工具私有配置
- `WP-CHINA-MiniProgram.zip`、其他 `*.zip`：发布包，不是源码
- `Prompts.txt`：任务草稿
- `node_modules/`、虚拟环境、日志、系统/编辑器临时文件

> 如果确实需要归档构建产物，使用 GitHub Releases / Gitee 发行版，不提交 zip 到主分支。

---

## 2. 远程仓库选择

任选其一：

| 平台 | 适用 | 建议 |
|---|---|---|
| GitHub | 公开协作、CI、国际访问 | 私有仓库或公开仓库均可 |
| Gitee | 国内访问、微信生态团队 | 国内网络更稳定 |
| 自建 GitLab | 企业内网 | 需要自行维护权限和备份 |

仓库命名建议：

```text
wp-china-miniprogram
```

可见性建议先 **Private**，确认无敏感数据和版权问题后再决定是否公开。

---

## 3. 远程地址与认证

### 3.1 HTTPS

```bash
git remote add origin https://github.com/<ACCOUNT>/wp-china-miniprogram.git
```

或 Gitee：

```bash
git remote add origin https://gitee.com/<ACCOUNT>/wp-china-miniprogram.git
```

HTTPS 推送时使用 Personal Access Token，不要把 token 写入仓库或 `.git/config` 的 URL。

### 3.2 SSH（推荐）

生成密钥：

```bash
ssh-keygen -t ed25519 -C "your-email@example.com"
```

Windows 公钥位置：

```text
%USERPROFILE%\.ssh\id_ed25519.pub
```

把公钥内容添加到 GitHub **Settings → SSH and GPG keys**，或 Gitee **设置 → SSH 公钥**。

测试：

```bash
ssh -T git@github.com
# 或
ssh -T git@gitee.com
```

配置远程：

```bash
git remote add origin git@github.com:<ACCOUNT>/wp-china-miniprogram.git
```

---

## 4. 首次上传流程

本地仓库已初始化并完成首次提交后，执行：

```bash
# 确认当前分支和状态
git status
git branch --show-current

# 绑定远程（只执行一次）
git remote add origin <REMOTE_URL>

# 推送 main
git push -u origin main
```

如果远程仓库创建时已生成 README，先拉取合并：

```bash
git pull --rebase origin main
git push -u origin main
```

如果远程默认分支不是 `main`：

```bash
git branch -M main
git push -u origin main
```

---

## 5. 日常提交流程

```bash
# 1. 同步
git pull --rebase

# 2. 查看改动
git status
git diff

# 3. 暂存
git add <files>

# 4. 提交
git commit -m "feat: add all-athlete ranking filters"

# 5. 推送
git push
```

### 提交信息约定

```text
feat: 新功能
fix: 修复
data: 数据重建或记录更新
docs: 文档
style: 仅样式
refactor: 重构
chore: 构建/配置
```

示例：

```text
feat: add all/sex/class filters to rankings
fix: return admin editor to list on back
data: rebuild venues, events and records
docs: add git upload protocol
```

---

## 6. 提交前检查清单

每次推送前至少执行：

```powershell
$env:PYTHONPATH="$PWD\.vendor"
python scripts\check_wxml.py
python scripts\check_project.py
```

```powershell
$node='C:\Users\amd9600\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
Get-ChildItem miniprogram -Recurse -Filter *.js | ForEach-Object { & $node --check $_.FullName }
```

然后确认：

```bash
git status --short
git diff --cached --stat
git ls-files | grep -E '(\.tmp|\.vendor|private\.config|\.zip$|Prompts\.txt)'
```

最后一条应无输出。

同时确认：

- [ ] 没有 token、密码、私钥、后台 Cookie
- [ ] 没有 `project.private.config.json`
- [ ] 没有 `.tmp/`、`.vendor/`、zip
- [ ] `README.md` 的截图为当前版本
- [ ] 小程序能编译、预览二维码可生成

> AppID `wxc8420e67843665a8` 会出现在 `project.config.json` 中，它属于项目标识而不是密钥；不要把 AppSecret 写入任何前端文件。

---

## 7. 分支与版本

建议：

```text
main        稳定可发布
dev         日常集成
feature/*   单功能
fix/*       修复
```

发布时打标签：

```bash
git tag -a v1.0.0 -m "WP China mini program 1.0.0"
git push origin v1.0.0
```

标签与微信后台的体验版/正式版版本号保持对应，例如：

| Git tag | 微信版本 |
|---|---|
| `v1.0.0` | 1.0.0 |
| `v1.1.0` | 1.1.0 |

回滚：

```bash
git revert <commit>
# 或从标签恢复
git checkout v1.0.0 -- .
```

不要对已推送历史执行 `git reset --hard` 后强推，除非确认没有其他人基于该分支工作。

---

## 8. 与微信发布流程的衔接

Git 只负责源码版本，不直接发布小程序。

推荐顺序：

1. 本地修改并提交
2. `git push`
3. 在另一台机器 `git clone` / `git pull`
4. 用微信开发者工具打开仓库根目录
5. 编译、预览
6. 上传体验版
7. 在微信公众平台：
   - 成员管理 → 体验成员：添加 `axlpig`、`Methano1`
   - 版本管理 → 开发版本 → 选为体验版
   - 生成体验版二维码
8. 体验验收通过后提交审核、发布

`project.private.config.json` 不进入 Git，因此每台开发机首次打开项目时由开发者工具自动生成本地配置。

---

## 9. 当前仓库状态

- 路径：`C:\Users\amd9600\Desktop\workspace\MiniProgram_WP`
- 分支：`main`
- 远程：尚未配置
- 首次提交：见 `git log --oneline`
- 需要用户提供：远程仓库 URL（GitHub / Gitee / 自建 GitLab）

绑定远程后即可执行：

```bash
git push -u origin main
```
