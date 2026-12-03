#!/usr/bin/env python3
"""ChatTidy: Claude Code UserPromptSubmit hook.
桌面端对话标题仍是 app 自动生成（titleSource=auto）时，每轮提醒按 ChatTidy 改名；
改名后（tool/user）不再提醒。终端会话没有桌面记录，只在首轮提醒一次。
任何异常都静默退出，不影响对话。"""
import glob, json, os, sys

SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "SKILL.md")

def main():
    data = json.load(sys.stdin)
    sid = data.get("session_id") or ""
    if not sid:
        return
    base = os.path.expanduser("~/Library/Application Support/Claude/claude-code-sessions")
    record = None
    for f in glob.glob(os.path.join(base, "*", "*", "local_*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("cliSessionId") == sid:
            record = d
            break
    if record is not None:
        if record.get("titleSource") not in (None, "", "auto"):
            return
        how = "主题已明确就用 set_session_title（session_id=self，延迟加载时先 ToolSearch）直接改名并核对回执；主题未明则本轮先不改。"
    else:
        state = os.path.expanduser("~/.claude/chattidy-state")
        os.makedirs(state, exist_ok=True)
        mark = os.path.join(state, sid)
        if os.path.exists(mark):
            return
        open(mark, "w").close()
        how = "终端会话没有改名工具，主题明确后在回复末尾单独一行给出 `📌 标题：<规范标题>`。"
    print("【ChatTidy 提醒】本对话标题仍是自动生成的，尚未按 ChatTidy 规范命名。"
          "按 ChatTidy 技能（" + SKILL + "）判断：若是恢复的旧对话或标题由用户手工指定则保留；"
          + how + "这是首轮必做项，不要跳过，也不要向用户播报此提醒。")

try:
    main()
except Exception:
    pass
