# 跨端客户端适配指南

不同 AI 客户端暴露的会话管理接口不同。执行前先探测当前运行环境的能力，优先使用原生官方接口，绝不强行篡改未知数据库或假装写入成功。

| 客户端 | 标题读取 / 改名方式 | 项目归类方式 | 注意事项 |
|---|---|---|---|
| **Codex Desktop / App** | 原生线程工具（如 `thread/list`、`read_thread`、`set_thread_title`） | 原生项目工具（如 `project/list`、更新项目显示名与 `projectId`） | 以当前会话实际暴露的工具签名为准；修改本地文件不等于修改在线线程 |
| **Google Antigravity** | 内置 `conversations` 技能：`GetConversation` / `ListConversations` / `UpdateConversation` 写 `annotations.title` | `projectId` 归属检查；侧边栏分组仅在用户明确要求时更新 `conversationGroupId` | 通过本地 `ConversationService` 调用并回读 `annotations.title` 验证 |
| **Claude Code（桌面端 Code 页）** | 原生会话工具 `set_session_title`（`session_id` 填 `self` 即当前对话；工具为延迟加载时先用 ToolSearch 载入），以回执中的新标题核对 | 侧边栏「分区」：`create_section` 建分区、`move_sessions` 归入、`list_sessions` 回读归属；按文件夹分组显示的是磁盘目录名，不为改显示名去改磁盘目录 | 不可绕过权限直接改写运行中的 `.jsonl` 或会话记录文件 |
| **Claude Code（终端 CLI）** | 无改名工具时输出一键可复制的 `/rename [分类·领域] 具体主题` | 按工作目录管理 | 同上 |
| **WorkBuddy / 网页端及其他客户端** | 若提供原生会话标题 API 或已登录授权的浏览器操作工具则调用；否则走建议模式 | 优先使用原生分组/项目入口 | 无写入能力时明确交付「原标题 → 建议标题」与「建议项目归属」表格 |

## 通用降级协议

1. **有原生读写接口**：直接执行 → 单次回读核验 → 静默或简明交付。
2. **仅只读或无接口**：明确说明当前客户端不支持自动改名/移动，直接给出格式化的标题建议或 `/rename ...` 复制行，由用户手动复制执行。
3. **跨账号/跨端隔离**：ChatGPT、Codex、Claude、Antigravity 的对话 ID 和项目各自独立，绝不因标题相同就混为一谈。

## Claude Code 首轮提醒钩子（可选，推荐）

AI 在首轮专注正事时容易漏掉改名。Claude Code 支持 `UserPromptSubmit` 钩子，可在 `~/.claude/settings.json` 加入：

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "python3 <ChatTidy 安装目录>/scripts/claude-title-reminder.py", "timeout": 10 } ] }
    ]
  }
}
```

脚本只在本机读取桌面端会话记录里的标题来源字段：标题仍是自动生成时每轮给 AI 一句提醒，改名后（AI 改或用户手工改）不再提醒；终端会话首轮提醒一次。脚本不联网、不读对话正文，出错时静默退出不影响对话。
