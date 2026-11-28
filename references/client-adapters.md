# 跨端客户端适配指南

不同 AI 客户端暴露的会话管理接口不同。执行前先探测当前运行环境的能力，优先使用原生官方接口，绝不强行篡改未知数据库或假装写入成功。

| 客户端 | 标题读取 / 改名方式 | 项目归类方式 | 注意事项 |
|---|---|---|---|
| **Codex Desktop / App** | 原生线程工具（如 `thread/list`、`read_thread`、`set_thread_title`） | 原生项目工具（如 `project/list`、更新项目显示名与 `projectId`） | 以当前会话实际暴露的工具签名为准；修改本地文件不等于修改在线线程 |
| **Google Antigravity** | 内置 `conversations` 技能：`GetConversation` / `ListConversations` / `UpdateConversation` 写 `annotations.title` | `projectId` 归属检查；侧边栏分组仅在用户明确要求时更新 `conversationGroupId` | 通过本地 `ConversationService` 调用并回读 `annotations.title` 验证 |
| **Claude Code** | 若版本提供会话改名工具/Hook 则调用；若 `/rename` 仅支持交互输入，则输出一键可复制的 `/rename [分类·领域] 具体主题` 指令 | 按工作目录或插件配置管理 | 不可绕过权限直接破坏运行中的 `.jsonl` 索引文件 |
| **WorkBuddy / 网页端及其他客户端** | 若提供原生会话标题 API 或已登录授权的浏览器操作工具则调用；否则走建议模式 | 优先使用原生分组/项目入口 | 无写入能力时明确交付「原标题 → 建议标题」与「建议项目归属」表格 |

## 通用降级协议

1. **有原生读写接口**：直接执行 → 单次回读核验 → 静默或简明交付。
2. **仅只读或无接口**：明确说明当前客户端不支持自动改名/移动，直接给出格式化的标题建议或 `/rename ...` 复制行，由用户手动复制执行。
3. **跨账号/跨端隔离**：ChatGPT、Codex、Claude、Antigravity 的对话 ID 和项目各自独立，绝不因标题相同就混为一谈。
