import os, sqlite3, json

db_path = os.path.expanduser("~/.config/Cursor/User/globalStorage/state.vscdb")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT key, value FROM cursorDiskKV")
rows = cur.fetchall()
conn.close()

hits = []
for key, value in rows:
    if not isinstance(value, str):
        continue
    if any(word in key.lower() for word in ["chat", "conversation", "composer", "history", "session"]):
        try:
            parsed = json.loads(value)
        except Exception:
            parsed = value
        hits.append({"key": key, "value": parsed})

out_file = "cursor_raw_chats.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(hits, f, indent=2, ensure_ascii=False)

print(f"✅ Exported {len(hits)} possible chat records to {out_file}")
