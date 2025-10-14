# Cursor2Notion

A collection of utilities for exporting Cursor AI chat transcripts and integrating them with Notion.

## Overview

This project provides tools to extract and export your Cursor AI conversations from the local SQLite database, format them as markdown files, and potentially integrate them with Notion for better organization and documentation.

## Features

- 🔍 **Extract all Cursor chat data** from local storage
- 📄 **Convert conversations to markdown format** with proper formatting
- 📁 **Organize chats by session** with timestamps and metadata
- 🚀 **Prepare data for Notion integration** (via other tools or manual import)

## Scripts

### 1. `export_all_cursor_chats.py`
A simple script that extracts all possible chat-related data from Cursor's local database.

**What it does:**
- Connects to Cursor's SQLite database at `~/.config/Cursor/User/globalStorage/state.vscdb`
- Searches for keys containing chat-related terms ("chat", "conversation", "composer", "history", "session")
- Exports raw data to `cursor_raw_chats.json`

**Usage:**
```bash
python export_all_cursor_chats.py
```

**Output:** `cursor_raw_chats.json` - Raw chat data for analysis

### 2. `export_cursor_transcripts_bubbleId.py`
A more sophisticated script that processes chat sessions into readable markdown files.

**What it does:**
- Extracts structured conversation sessions from Cursor's database
- Processes individual chat bubbles (user/assistant messages)
- Generates individual markdown files for each session
- Creates a combined `all_chats.md` file with all conversations

**Usage:**
```bash
python export_cursor_transcripts_bubbleId.py
```

**Output:** 
- `cursor_current_chats/` directory containing:
  - Individual `.md` files for each chat session
  - `all_chats.md` - Combined file with all conversations

## Prerequisites

- **Python 3.6+** with built-in libraries (`os`, `sqlite3`, `json`, `datetime`)
- **Cursor AI IDE** installed and used (creates the local database)
- **Linux/macOS** (Windows users need to adjust the database path)

## Installation & Setup

1. **Clone or download** this repository:
   ```bash
   git clone <repository-url>
   cd cursor2notion
   ```

2. **Verify Cursor database location:**
   - Linux/macOS: `~/.config/Cursor/User/globalStorage/state.vscdb`
   - Windows: `%APPDATA%\Cursor\User\globalStorage\state.vscdb`

3. **Ensure Cursor is closed** before running the export scripts to avoid database locks.

## Usage

### Basic Export

1. **Extract raw data:**
   ```bash
   python export_all_cursor_chats.py
   ```

2. **Generate formatted transcripts:**
   ```bash
   python export_cursor_transcripts_bubbleId.py
   ```

3. **Find your exported chats:**
   - Individual sessions: `cursor_current_chats/*.md`
   - Combined file: `cursor_current_chats/all_chats.md`

### File Structure

After running the scripts, you'll have:

```
cursor2notion/
├── cursor_raw_chats.json          # Raw exported data
├── cursor_current_chats/          # Formatted chat transcripts
│   ├── all_chats.md              # Combined conversations
│   ├── SessionName_sessionId.md   # Individual chat sessions
│   └── ...
└── export_scripts...
```

## Output Format

Each exported chat session includes:

- **Title** (session name or auto-generated)
- **Session ID** and **creation timestamp**
- **Conversation history** with clear **User/Assistant** labels
- **Markdown formatting** for easy reading and import

Example output:
```markdown
# Debugging AirflowDNSRecord delete errors

_Session ID: 6c2ade7e-29a0-4fa9-bdce-9dd7b04f16dc_
_Created: 2025-10-14 15:30_

**User**: How do I fix this DNS record deletion error?

**Assistant**: I can help you debug the DNS record deletion error...
```

## Notion Integration

While this tool prepares your Cursor chats for Notion, you have several options for the actual integration:

1. **Manual Import:** Copy-paste from the generated `.md` files
2. **Notion API:** Use the exported data with Notion's API
3. **Third-party tools:** Use tools like Zapier for automated workflows
4. **Custom scripts:** Build upon this foundation for automated syncing

## Troubleshooting

### Common Issues

**Database not found:**
- Ensure Cursor is installed and has been used
- Check if the database path exists for your OS
- On Windows, update the path in scripts to use `%APPDATA%`

**Empty exports:**
- Make sure you have actual chat history in Cursor
- Try closing Cursor completely before running scripts
- Check file permissions on the database

**Permission errors:**
- Ensure you have read access to Cursor's config directory
- Run scripts from a location where you have write permissions

## Contributing

Feel free to submit issues and enhancement requests! Common improvements could include:

- Windows path support
- Direct Notion API integration
- Better error handling
- Configuration file support
- Export filtering by date/topic

## License

This project is provided as-is for educational and personal use. Please respect Cursor AI's terms of service when using this tool.

## Disclaimer

This tool accesses Cursor's local database files. Always:
- **Backup your data** before running scripts
- **Close Cursor** before running exports
- **Test with small datasets** first
- **Use at your own risk**

The database structure may change with Cursor updates, potentially requiring script modifications.
