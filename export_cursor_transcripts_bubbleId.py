import os, sqlite3, json
from datetime import datetime

db_path = os.path.expanduser("~/.config/Cursor/User/globalStorage/state.vscdb")

out_dir = os.path.join(os.getcwd(), "cursor_current_chats")
os.makedirs(out_dir, exist_ok=True)

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT key, value FROM cursorDiskKV")
rows = cur.fetchall()
conn.close()

sessions, bubble_map = {}, {}
for key, value in rows:
    if not isinstance(value, str):
        continue
    try:
        data = json.loads(value)
    except Exception:
        continue

    if key.startswith("composerData:"):
        sessions[key.split(":", 1)[1]] = data
    elif key.startswith("bubbleId:"):
        bubble_map[key] = data

def bubble_markdown(bubble):
    if not isinstance(bubble, dict):
        return None

    # Detect role based on type
    bubble_type = bubble.get("type")
    if bubble_type == 1:
        prefix = "**User**"
    elif bubble_type == 2:
        prefix = "**Assistant**"
    else:
        prefix = "**Unknown**"

    # Extract text from bubble content
    text = None
    if isinstance(bubble.get("text"), str) and bubble["text"].strip():
        text = bubble["text"]
    elif isinstance(bubble.get("content"), str):
        text = bubble["content"]
    elif isinstance(bubble.get("content"), list):
        text = " ".join(
            c.get("text", "")
            for c in bubble["content"]
            if isinstance(c, dict) and "text" in c
        )

    return f"{prefix}: {text.strip()}" if text else None


def ts_to_date(ts):
    try:
        return datetime.fromtimestamp(int(ts) / 1000).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "unknown"


combined_lines = ["# Cursor Chat Export\n"]

for sid, sdata in sessions.items():
    title = sdata.get("name", f"session-{sid}")
    created = ts_to_date(sdata.get("createdAt"))
    filename = f"{title.replace(' ', '_')}_{sid}.md"

    lines = [f"# {title}\n", f"_Session ID: {sid}_", f"_Created: {created}_\n"]

    headers = sdata.get("fullConversationHeadersOnly", [])
    for h in headers:
        bid = h.get("bubbleId")
        if not bid:
            continue

        # Look up the right bubble by matching bubbleId:<sessionId>:<bubbleUUID>
        for k, b in bubble_map.items():
            if k.startswith(f"bubbleId:{sid}:") and bid in k:
                text = bubble_markdown(b)
                if text:
                    lines.append(text)

    out_path = os.path.join(out_dir, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(lines))

    combined_lines.append("\n\n".join(lines))
    combined_lines.append("\n---\n")

with open(os.path.join(out_dir, "all_chats.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(combined_lines))

print(f"✅ Exported {len(sessions)} sessions into {out_dir} with transcripts")
