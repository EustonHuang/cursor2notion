# Cursor2Notion

A collection of utilities for exporting Cursor AI chat transcripts and integrating them with Notion.

## Overview

This project provides tools to extract and export your Cursor AI conversations from the local SQLite database, format them as markdown files, and potentially integrate them with Notion for better organization and documentation.

## Features

- 🔍 **Extract all Cursor chat data** from local storage
- 📄 **Convert conversations to markdown format** with proper formatting
- 📁 **Organize chats by session** with timestamps and metadata
- ⚡ **Automatically upload to Notion** with toggle lists for conversations
- 🎨 **Rich markdown formatting** - Headings, code blocks, bullet/numbered lists
- 🔄 **Smart duplicate detection** prevents re-uploading existing chats
- 📊 **Progress tracking and reports** for batch operations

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

### 3. `cursor_to_notion.py` ⭐ NEW!
**Automatically transfer all Cursor chat transcripts to your Notion database!**

**What it does:**
- Reads all markdown chat files from `cursor_current_chats/` directory
- Extracts title, session ID, created date, and conversation content
- Creates Notion pages with toggle lists for User/Assistant conversations
- Automatically skips chats that already exist in Notion (based on Session ID)
- Provides detailed progress and summary reports

**Features:**
- 🔄 **Automatic duplicate detection** - won't create duplicate pages
- 📋 **Toggle list format** - User questions as toggles, Assistant responses as content
- 🎨 **Full markdown formatting** - Converts headings, code blocks, lists to proper Notion blocks
- 📊 **Progress tracking** - See exactly what's being processed
- ⚡ **Batch processing** - Upload all chats at once
- 🛡️ **Error handling** - Gracefully handles issues with individual files
- 🚫 **Smart filtering** - Automatically skips session-*.md files

**Usage:**
```bash
# Set up your Notion credentials
export NOTION_API_KEY='secret_your_integration_token'
export NOTION_DATABASE_ID='your_database_id'

# Run the script
python cursor_to_notion.py
```

**Requirements:**
- Python 3.6+
- `requests` library (`pip install requests`)
- Notion integration token and database ID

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

## Notion Integration - Automated Upload

### Setup Steps

1. **Create a Notion Integration**
   - Go to [notion.com/my-integrations](https://www.notion.com/my-integrations)
   - Click "New integration"
   - Copy your integration token (starts with `secret_`)

2. **Prepare Your Notion Database**
   - Create or open a database in Notion
   - Add these properties:
     - **Name** (Title type)
     - **Session ID** (Text type)
     - **Created** (Text type)
   - Click "..." → "Add connections" → Select your integration

3. **Get Your Database ID**
   - Open your database in Notion
   - Copy the URL - it looks like: `https://www.notion.so/workspace/DATABASE_ID?v=...`
   - The `DATABASE_ID` is the part between workspace and `?v=`

4. **Configure Environment Variables**
   ```bash
   export NOTION_API_KEY='secret_your_integration_token'
   export NOTION_DATABASE_ID='your_database_id'
   ```

5. **Run the Script**
   ```bash
   python cursor_to_notion.py
   ```

### What You'll Get

Each chat becomes a Notion page with:
- **Title** in the Name column
- **Session ID** for tracking
- **Created date** timestamp
- **Toggle lists** for conversations:
  - Toggle heading = User's question
  - Toggle content = Assistant's response with **full markdown formatting**

### Markdown Formatting Support

The script automatically converts markdown formatting to proper Notion blocks:

| Markdown | Notion Result |
|----------|---------------|
| `# Heading` | Large Heading (H1) |
| `## Heading` | Medium Heading (H2) |
| `### Heading` | Small Heading (H3) |
| ` ```code``` ` | Code block with syntax highlighting |
| `- Item` or `* Item` | Bullet list (•) |
| `1. Item` | Numbered list (1. 2. 3.) |
| Regular text | Paragraph |

**Supported code languages:** bash, python, javascript, typescript, java, go, rust, sql, and more.

#### Example: Before and After

**Your Markdown (in Cursor chat):**
```markdown
## Option 1: Skip sudo and use root directly

Instead of `sudo su`, you can become root directly:

```bash
docker compose exec -it --user root airflow-worker bash
```

- Removed the Python dependency
- Quoted all `aws configure set` values  
- Exits with 0 on success
```

**Result in Notion:**
- **Option 1: Skip sudo and use root directly** (displayed as Heading 2)
- "Instead of `sudo su`, you can become root directly:" (paragraph)
- `docker compose exec -it --user root airflow-worker bash` (code block with bash highlighting)
- • Removed the Python dependency (bullet point)
- • Quoted all `aws configure set` values (bullet point)
- • Exits with 0 on success (bullet point)

### Alternative Methods

If you prefer not to use the automated script:
- **Manual Import:** Copy-paste from the generated `.md` files
- **Third-party tools:** Use tools like Zapier for custom workflows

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
