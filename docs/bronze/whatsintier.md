# Bronze Tier - What's Included

## Overview

The Bronze Tier is the **Foundation Layer** of the AI Employee system. It provides the minimum viable infrastructure for Qwen Code to read from and write to an Obsidian vault, with one working watcher script for file system monitoring.

**Estimated Setup Time:** 8-12 hours

---

## Files Implemented

### 1. Obsidian Vault Structure

**Location:** `/vault/`

| Folder/File | Purpose |
|-------------|---------|
| `Dashboard.md` | Real-time summary of tasks, metrics, and activity |
| `Company_Handbook.md` | Rules of engagement for AI behavior |
| `Business_Goals.md` | Q1 2026 objectives and key metrics |
| `/Inbox/` | Drop folder for file watcher |
| `/Needs_Action/` | Pending tasks requiring processing |
| `/Plans/` | Qwen-generated plans for multi-step tasks |
| `/Pending_Approval/` | Tasks awaiting human review |
| `/Approved/` | Approved tasks ready for execution |
| `/Rejected/` | Rejected tasks (logged and discarded) |
| `/Done/` | Completed tasks archive |
| `/Logs/` | System and action logs |
| `/Briefings/` | CEO briefings and reports |
| `/Invoices/` | Generated invoices |
| `/Accounting/` | Financial records |

### 2. Python Source Files

**Location:** `/src/`

| File | Purpose |
|------|---------|
| `__init__.py` | Package initialization |
| `base_watcher.py` | Abstract base class for all watchers |
| `file_watcher.py` | File system watcher (monitors /Inbox for new files) |
| `gmail_watcher.py` | Gmail API watcher (monitors unread emails) |
| `orchestrator.py` | Main orchestration script that triggers Qwen Code |

### 3. Configuration Files

**Location:** `/` (root)

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies (minimal for Bronze) |
| `pyproject.toml` | UV project configuration |

---

## How Files Connect

```
┌─────────────────────────────────────────────────────────────┐
│                    USER DROPS FILE                          │
│                    (in /vault/Inbox/)                       │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  FILE WATCHER                               │
│  (src/file_watcher.py - runs every 30s)                    │
│                                                             │
│  1. Detects new file in /Inbox/                            │
│  2. Creates action file in /Needs_Action/                  │
│  3. Logs action to /Logs/                                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  ORCHESTRATOR                               │
│  (src/orchestrator.py - runs every 60s)                    │
│                                                             │
│  1. Detects files in /Needs_Action/                        │
│  2. Creates processing prompt                              │
│  3. Triggers Qwen Code (or notifies user)                  │
│  4. Updates Dashboard.md                                   │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  QWEN CODE                                  │
│  (Manual or automated trigger)                              │
│                                                             │
│  1. Reads task from /Needs_Action/                         │
│  2. Reads Company_Handbook.md for rules                    │
│  3. Creates plan in /Plans/                                │
│  4. Executes or requests approval                          │
│  5. Moves completed task to /Done/                         │
│  6. Updates Dashboard.md                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## Architecture Components

### Watcher Layer (Perception)

- **BaseWatcher** (`base_watcher.py`): Abstract class providing:
  - Logging setup
  - File creation utilities
  - Frontmatter generation
  - Main run loop

- **FileDropWatcher** (`file_watcher.py`): Concrete implementation:
  - Monitors `/vault/Inbox/` for new files
  - Creates action files with metadata
  - Tracks file hashes to avoid duplicates

- **GmailWatcher** (`gmail_watcher.py`): Optional Gmail integration:
  - Monitors Gmail for unread messages
  - Creates action files with email content
  - Priority detection based on keywords

### Orchestration Layer (Reasoning Trigger)

- **Orchestrator** (`orchestrator.py`):
  - Monitors `/Needs_Action/` for pending tasks
  - Creates processing prompts for Qwen Code
  - Executes approved tasks
  - Updates Dashboard.md with current status

### Memory Layer (Storage)

- **Obsidian Vault**:
  - Markdown-based storage
  - Human-readable format
  - Version control friendly
  - Dashboard for real-time status

---

## Key Features

### ✅ Implemented

1. **Vault Structure**: Complete folder hierarchy for task lifecycle
2. **Dashboard.md**: Real-time status tracking
3. **Company Handbook**: Rules and guidelines for AI behavior
4. **Business Goals**: Objective tracking template
5. **File Watcher**: Working watcher for file drops
6. **Base Watcher**: Reusable pattern for future watchers
7. **Orchestrator**: Task processing and Qwen triggering
8. **Logging**: All actions logged to `/Logs/`

### 🔧 Optional (Not Required for Bronze)

- Gmail API integration (requires Google Cloud setup)
- WhatsApp watcher (requires Playwright)
- MCP servers for external actions
- Automated Qwen Code triggering

---

## Data Flow

1. **Input**: User drops file in `/vault/Inbox/`
2. **Detection**: File Watcher creates action file in `/Needs_Action/`
3. **Processing**: Orchestrator triggers Qwen Code
4. **Planning**: Qwen creates plan in `/Plans/`
5. **Action**: Qwen executes or requests approval
6. **Completion**: Task moved to `/Done/`, Dashboard updated

---

## Next Steps (Silver Tier)

To advance to Silver Tier, add:

1. Second watcher (Gmail or WhatsApp)
2. MCP server for external actions (email sending)
3. Human-in-the-loop approval workflow
4. Scheduled tasks via cron/Task Scheduler
5. LinkedIn posting capability

---

*Bronze Tier completes the foundation. The system can now detect file drops and trigger Qwen Code for processing.*
