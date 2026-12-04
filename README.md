# workbuddy-projects

本机 WorkBuddy 的脚本、自动化产物与学习材料版本库。

## 目录结构

| 路径 | 用途 |
|---|---|
| `agent-toolkit/` | 一键体检、温度/服务检查、OUS 上传、采集简报、仓库自检 |
| `cloudbase/migrations/` | CloudBase PostgreSQL 迁移 SQL（可回滚） |
| `generated-images/` | 3D 查看器、语音测试样本等轻量交付物 |
| 根目录 `*.html` / `*.md` | 方案文档、作业解答、校园资料 |

## 快速开始

```bash
# 仓库自检（无需 pytest，标准库实现）
python agent-toolkit/repo_check.py

# 自检脚本自身
python agent-toolkit/repo_check.py --test

# 机器可读输出
python agent-toolkit/repo_check.py --json
```

解释器：直接敲 `python` 可用（解析到 `.workbuddy/binaries/python/...`，3.13）。
也可用 `.dsh/dsh-primary-runtime/dependencies/python/python.exe`（3.12）。两者均已实测通过。
注意别碰到 Windows 商店别名（`WindowsApps/python.exe`，点了会弹应用商店）——当前 PATH 优先的是 WorkBuddy 的 Python，正常敲没问题。

## 约定

- **隐私优先**：照片、3D 模型、壁纸、系统回滚文件、`.workbuddy/` 记忆目录均在 `.gitignore` 中排除，不入库。
- **提交信息**：`<type>: <简述>`（feat / fix / docs / chore / test）。
- **验证**：代码改完必须跑 `repo_check.py`，报告里写清结果，不写未验证的结论。
- **临时文件**：一次性脚本放 `agent-toolkit/_scratch/`，任务结束清理（已 gitignore）。

## 远端

- 仓库：`git@github.com:643199910-star/workbuddy-projects.git`
- 分支：`main`
- GitHub 连接器（Copilot MCP）**只读**，写操作走本地 git + SSH。

## 当前状态

自检脚本 `repo_check.py` 是仓库的基础验证入口，随代码演进持续扩展检查项。
