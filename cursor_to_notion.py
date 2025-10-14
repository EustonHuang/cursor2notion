#!/usr/bin/env python3
"""
Transfer Cursor chat transcripts to Notion database.
This script reads markdown files from cursor_current_chats directory and 
creates/updates pages in a Notion database with toggle lists for conversations.
"""

import os
import re
import json
import requests
from datetime import datetime
from pathlib import Path

# Notion API Configuration
NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")
NOTION_DATABASE_ID = os.environ.get("NOTION_DATABASE_ID", "")
NOTION_API_VERSION = "2022-06-28"
NOTION_API_URL = "https://api.notion.com/v1"


class NotionClient:
    """Client for interacting with Notion API."""
    
    def __init__(self, api_key, database_id):
        self.api_key = api_key
        self.database_id = database_id
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Notion-Version": NOTION_API_VERSION
        }
    
    def create_page(self, title, session_id, created_date, conversation_blocks):
        """Create a new page in the Notion database."""
        
        # Format the date as ISO 8601
        try:
            # Parse the date string (e.g., "2025-08-19 13:55")
            dt = datetime.strptime(created_date, "%Y-%m-%d %H:%M")
            iso_date = dt.isoformat()
        except Exception as e:
            print(f"  Warning: Could not parse date '{created_date}': {e}")
            iso_date = datetime.now().isoformat()
        
        data = {
            "parent": {"database_id": self.database_id},
            "properties": {
                "Name": {
                    "title": [
                        {
                            "text": {
                                "content": title
                            }
                        }
                    ]
                },
                "Session ID": {
                    "rich_text": [
                        {
                            "text": {
                                "content": session_id
                            }
                        }
                    ]
                },
                "Created": {
                    "rich_text": [
                        {
                            "text": {
                                "content": created_date
                            }
                        }
                    ]
                }
            },
            "children": conversation_blocks
        }
        
        response = requests.post(
            f"{NOTION_API_URL}/pages",
            headers=self.headers,
            json=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"  Error creating page: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    
    def query_database(self, session_id):
        """Query database to check if a page with this session ID already exists."""
        data = {
            "filter": {
                "property": "Session ID",
                "rich_text": {
                    "equals": session_id
                }
            }
        }
        
        response = requests.post(
            f"{NOTION_API_URL}/databases/{self.database_id}/query",
            headers=self.headers,
            json=data
        )
        
        if response.status_code == 200:
            results = response.json().get("results", [])
            return results[0] if results else None
        else:
            print(f"  Error querying database: {response.status_code}")
            return None


class CursorChatParser:
    """Parser for Cursor chat markdown files."""
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.title = ""
        self.session_id = ""
        self.created = ""
        self.conversations = []
    
    def parse(self):
        """Parse the markdown file and extract metadata and conversations."""
        with open(self.file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        # Extract title (first line with # heading)
        for line in lines:
            if line.startswith('# '):
                self.title = line[2:].strip()
                break
        
        # Extract Session ID
        session_match = re.search(r'_Session ID:\s*([a-f0-9\-]+)_', content)
        if session_match:
            self.session_id = session_match.group(1)
        
        # Extract Created date
        created_match = re.search(r'_Created:\s*(.+?)_', content)
        if created_match:
            self.created = created_match.group(1).strip()
        
        # Parse conversations (User/Assistant pairs)
        self._parse_conversations(content)
        
        return self
    
    def _parse_conversations(self, content):
        """Parse the conversation content into User/Assistant pairs."""
        # Split by **User**: or **Assistant**:
        pattern = r'\*\*(User|Assistant)\*\*:\s*'
        parts = re.split(pattern, content)
        
        current_user_content = []
        current_assistant_content = []
        
        i = 1  # Skip the first part (header)
        while i < len(parts):
            if i >= len(parts):
                break
            
            role = parts[i]
            content_text = parts[i + 1] if i + 1 < len(parts) else ""
            
            if role == "User":
                # If we have previous assistant content, save it
                if current_user_content or current_assistant_content:
                    self.conversations.append({
                        "user": "\n".join(current_user_content),
                        "assistant": "\n".join(current_assistant_content)
                    })
                    current_user_content = []
                    current_assistant_content = []
                
                current_user_content.append(content_text.strip())
            
            elif role == "Assistant":
                current_assistant_content.append(content_text.strip())
            
            i += 2
        
        # Add the last conversation
        if current_user_content or current_assistant_content:
            self.conversations.append({
                "user": "\n".join(current_user_content),
                "assistant": "\n".join(current_assistant_content)
            })
    
    def to_notion_blocks(self):
        """Convert conversations to Notion toggle blocks."""
        blocks = []
        
        for conv in self.conversations:
            user_text = conv.get("user", "").strip()
            assistant_text = conv.get("assistant", "").strip()
            
            if not user_text:
                continue
            
            # Create toggle list item with user question as toggle text
            # and assistant response as toggle content
            # Notion has a 2000 character limit, so we need to truncate
            user_preview = f"{user_text}"
            if len(user_preview) > 1990:
                user_preview = user_preview[:1987] + "..."
            
            toggle_block = {
                "object": "block",
                "type": "toggle",
                "toggle": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": user_preview
                            }
                        }
                    ],
                    "children": []
                }
            }
            
            # Add assistant response as children of the toggle
            if assistant_text:
                # Parse markdown and convert to Notion blocks
                notion_blocks = self._parse_markdown_to_blocks(assistant_text)
                for block in notion_blocks[:50]:  # Limit to 50 blocks
                    toggle_block["toggle"]["children"].append(block)
            
            blocks.append(toggle_block)
        
        return blocks
    
    def _parse_markdown_to_blocks(self, text):
        """Parse markdown text and convert to Notion blocks."""
        blocks = []
        lines = text.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Check for code blocks
            if line.strip().startswith('```'):
                code_lines = []
                language = line.strip()[3:].strip() or "plain text"
                i += 1
                
                # Collect code block content
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                
                # Create code block
                code_content = '\n'.join(code_lines)
                if len(code_content) > 1990:
                    code_content = code_content[:1987] + "..."
                
                blocks.append({
                    "object": "block",
                    "type": "code",
                    "code": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": code_content}
                        }],
                        "language": language if language in ["bash", "python", "javascript", "typescript", "java", "go", "rust", "sql"] else "plain text"
                    }
                })
                i += 1
                continue
            
            # Check for headings
            if line.strip().startswith('# '):
                heading_text = line.strip()[2:].strip()
                if len(heading_text) > 1990:
                    heading_text = heading_text[:1987] + "..."
                blocks.append({
                    "object": "block",
                    "type": "heading_1",
                    "heading_1": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": heading_text}
                        }]
                    }
                })
                i += 1
                continue
            
            if line.strip().startswith('## '):
                heading_text = line.strip()[3:].strip()
                if len(heading_text) > 1990:
                    heading_text = heading_text[:1987] + "..."
                blocks.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": heading_text}
                        }]
                    }
                })
                i += 1
                continue
            
            if line.strip().startswith('### '):
                heading_text = line.strip()[4:].strip()
                if len(heading_text) > 1990:
                    heading_text = heading_text[:1987] + "..."
                blocks.append({
                    "object": "block",
                    "type": "heading_3",
                    "heading_3": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": heading_text}
                        }]
                    }
                })
                i += 1
                continue
            
            # Check for bullet points
            if line.strip().startswith('- ') or line.strip().startswith('* '):
                bullet_text = line.strip()[2:].strip()
                if len(bullet_text) > 1990:
                    bullet_text = bullet_text[:1987] + "..."
                blocks.append({
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": bullet_text}
                        }]
                    }
                })
                i += 1
                continue
            
            # Check for numbered lists (1. 2. 3. etc.)
            if re.match(r'^\d+\.\s', line.strip()):
                # Remove the number prefix
                numbered_text = re.sub(r'^\d+\.\s+', '', line.strip())
                if len(numbered_text) > 1990:
                    numbered_text = numbered_text[:1987] + "..."
                blocks.append({
                    "object": "block",
                    "type": "numbered_list_item",
                    "numbered_list_item": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": numbered_text}
                        }]
                    }
                })
                i += 1
                continue
            
            # Regular paragraph - collect multiple lines until empty line or special syntax
            para_lines = []
            while i < len(lines):
                current_line = lines[i]
                
                # Stop at empty line, code block, heading, bullet point, or numbered list
                if (not current_line.strip() or 
                    current_line.strip().startswith('```') or
                    current_line.strip().startswith('#') or
                    current_line.strip().startswith('- ') or
                    current_line.strip().startswith('* ') or
                    re.match(r'^\d+\.\s', current_line.strip())):
                    break
                
                para_lines.append(current_line)
                i += 1
            
            # Create paragraph if we have content
            if para_lines:
                para_text = '\n'.join(para_lines).strip()
                if para_text:
                    if len(para_text) > 1990:
                        para_text = para_text[:1987] + "..."
                    
                    blocks.append({
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [{
                                "type": "text",
                                "text": {"content": para_text}
                            }]
                        }
                    })
            else:
                i += 1
        
        return blocks
    
    def _split_into_paragraphs(self, text):
        """Split text into paragraphs, preserving structure."""
        # Split by double newlines or single newlines
        paragraphs = []
        current_para = []
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                if current_para:
                    paragraphs.append('\n'.join(current_para))
                    current_para = []
            else:
                current_para.append(line)
        
        if current_para:
            paragraphs.append('\n'.join(current_para))
        
        return [p for p in paragraphs if p.strip()]


def process_cursor_chats(chats_dir, notion_client, skip_existing=True):
    """Process all cursor chat files and upload to Notion."""
    chats_path = Path(chats_dir)
    
    if not chats_path.exists():
        print(f"Error: Directory '{chats_dir}' does not exist.")
        return
    
    # Get all markdown files except all_chats.md and session-*.md files
    md_files = [f for f in chats_path.glob("*.md") 
                if f.name != "all_chats.md" and not f.name.startswith("session-")]
    
    print(f"Found {len(md_files)} chat files to process.\n")
    print(f"(Skipping session-*.md files)\n")
    
    success_count = 0
    skip_count = 0
    error_count = 0
    
    for md_file in md_files:
        print(f"Processing: {md_file.name}")
        
        try:
            # Parse the markdown file
            parser = CursorChatParser(md_file)
            parser.parse()
            
            if not parser.title or not parser.session_id:
                print(f"  Warning: Missing title or session ID, skipping.")
                error_count += 1
                continue
            
            print(f"  Title: {parser.title}")
            print(f"  Session ID: {parser.session_id}")
            print(f"  Created: {parser.created}")
            print(f"  Conversations: {len(parser.conversations)}")
            
            # Check if page already exists
            if skip_existing:
                existing_page = notion_client.query_database(parser.session_id)
                if existing_page:
                    print(f"  ⏭️  Page already exists, skipping.")
                    skip_count += 1
                    continue
            
            # Convert to Notion blocks
            notion_blocks = parser.to_notion_blocks()
            
            # Create page in Notion
            result = notion_client.create_page(
                title=parser.title,
                session_id=parser.session_id,
                created_date=parser.created,
                conversation_blocks=notion_blocks
            )
            
            if result:
                print(f"  ✅ Successfully created page in Notion!")
                success_count += 1
            else:
                print(f"  ❌ Failed to create page.")
                error_count += 1
        
        except Exception as e:
            print(f"  ❌ Error: {e}")
            error_count += 1
        
        print()
    
    print("\n" + "="*60)
    print(f"Summary:")
    print(f"  ✅ Successfully created: {success_count}")
    print(f"  ⏭️  Skipped (already exist): {skip_count}")
    print(f"  ❌ Errors: {error_count}")
    print(f"  📊 Total processed: {len(md_files)}")
    print("="*60)


def main():
    """Main entry point."""
    print("="*60)
    print("Cursor Chats to Notion Transfer Script")
    print("="*60)
    print()
    
    # Check for required environment variables
    if not NOTION_API_KEY:
        print("❌ Error: NOTION_API_KEY environment variable not set.")
        print("\nTo set it, run:")
        print("  export NOTION_API_KEY='your-notion-integration-token'")
        print("\nGet your token from: https://www.notion.com/my-integrations")
        return
    
    if not NOTION_DATABASE_ID:
        print("❌ Error: NOTION_DATABASE_ID environment variable not set.")
        print("\nTo set it, run:")
        print("  export NOTION_DATABASE_ID='your-database-id'")
        print("\nYou can find the database ID in your Notion database URL:")
        print("  https://notion.so/<workspace>/<database_id>?v=...")
        return
    
    print(f"✅ Notion API Key: {NOTION_API_KEY[:10]}...")
    print(f"✅ Database ID: {NOTION_DATABASE_ID[:10]}...")
    print()
    
    # Initialize Notion client
    notion_client = NotionClient(NOTION_API_KEY, NOTION_DATABASE_ID)
    
    # Process cursor chats
    chats_dir = "cursor_current_chats"
    process_cursor_chats(chats_dir, notion_client, skip_existing=True)


if __name__ == "__main__":
    main()

