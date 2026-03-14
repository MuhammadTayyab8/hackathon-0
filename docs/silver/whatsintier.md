# Silver Tier - What's Included

## Overview

The Silver Tier builds upon the Bronze Foundation to create a **Functional Assistant** with multiple watchers, MCP servers for external actions, human-in-the-loop approval workflow, and scheduling capabilities.

**Estimated Setup Time:** 20-30 hours

---

## Files Implemented

### 1. Agent Skills (`.qwen/skills/`)

These are **actual Qwen Code Agent Skills** that define capabilities for autonomous task execution.

| Skill | Location | Purpose |
|-------|----------|---------|
| Email Management | `.qwen/skills/email-management/SKILL.md` | Email reading, composing, sending with approval rules |
| WhatsApp Management | `.qwen/skills/whatsapp-management/SKILL.md` | WhatsApp message monitoring and responses |
| LinkedIn Posting | `.qwen/skills/linkedin-posting/SKILL.md` | LinkedIn content creation and posting |
| Planning & Task | `.qwen/skills/planning-task/SKILL.md` | Multi-step task planning and execution |
| Approval Workflow | `.qwen/skills/approval-workflow/SKILL.md` | Human-in-the-loop approval system |
| Browsing (Existing) | `.qwen/skills/browsing-with-playwright/` | Browser automation via Playwright |

### 2. Skill Documentation (`/skills/`)

Detailed skill documentation for reference:

| File | Purpose |
|------|---------|
| `SKILLS.md` | Master index of all available skills |
| `email-management.md` | Detailed email handling procedures |
| `whatsapp-management.md` | WhatsApp monitoring procedures |
| `linkedin-posting.md` | LinkedIn posting procedures |
| `planning-task-management.md` | Task planning procedures |
| `approval-workflow.md` | Approval workflow procedures |

### 3. Watchers (`/src/`)

| File | Purpose |
|------|---------|
| `base_watcher.py` | Abstract base class for all watchers |
| `file_watcher.py` | Monitors drop folder for new files |
| `gmail_watcher.py` | Monitors Gmail for unread messages (Gmail API) |
| `whatsapp_watcher.py` | Monitors WhatsApp Web for priority messages (Playwright) |
| `orchestrator.py` | Main orchestration with Qwen reasoning loop |
| `approval_workflow.py` | Manages approval requests and execution |
| `scheduler.py` | Time-based and recurring task scheduling |

### 4. MCP Servers (`/mcp/`)

| File | Purpose |
|------|---------|
| `email_server.py` | Email sending via Gmail API |
| `linkedin_server.py` | LinkedIn posting via Playwright |

### 5. Configuration (`/config/`)

| File | Purpose |
|------|---------|
| `schedules.json` | Auto-generated schedule configuration |

### 6. Vault Structure (Updated)

| Folder/File | Purpose |
|-------------|---------|
| `/Pending_Approval/` | Actions awaiting human review |
| `/Approved/` | Approved actions ready for execution |
| `/Rejected/` | Rejected or expired actions |
| `/Plans/` | Qwen-generated plans for tasks |
| `/Briefings/` | CEO briefings and reports |
| `/Content_Calendar.md` | LinkedIn posting schedule |

---

## How Files Connect

```
┌─────────────────────────────────────────────────────────────────────┐
│                        EXTERNAL SOURCES                             │
│  Gmail API  │  WhatsApp Web  │  File System  │  Scheduled Tasks    │
└──────┬──────┴────────┬────────┴───────┬────────┴─────────┬─────────┘
       │               │                │                  │
       ▼               ▼                ▼                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      WATCHERS (Perception)                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐ │
│  │ Gmail        │ │ WhatsApp     │ │ File         │ │ Scheduler  │ │
│  │ Watcher      │ │ Watcher      │ │ Watcher      │ │            │ │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └─────┬──────┘ │
└─────────┼────────────────┼────────────────┼────────────────┼────────┘
          │                │                │                │
          ▼                ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Memory)                          │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ /Needs_Action/  │  /Plans/  │  /Pending_Approval/           │   │
│  ├─────────────────────────────────────────────────────────────┤   │
│  │ /Approved/  │  /Rejected/  │  /Done/  │  /Logs/             │   │
│  ├─────────────────────────────────────────────────────────────┤   │
│  │ Dashboard.md  │  Company_Handbook.md  │  Business_Goals.md  │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR (Reasoning Trigger)                  │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │ 1. Detects pending tasks in /Needs_Action/                    │ │
│  │ 2. Creates comprehensive prompt with skills context           │ │
│  │ 3. Triggers Qwen Code for reasoning                           │ │
│  │ 4. Monitors /Approved/ for execution                          │ │
│  │ 5. Checks scheduled tasks                                     │ │
│  │ 6. Updates Dashboard.md                                       │ │
│  └───────────────────────────────────────────────────────────────┘ │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      QWEN CODE (Reasoning)                          │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │ Loads relevant skills from /skills/                           │ │
│  │ Reads Company_Handbook.md for rules                           │ │
│  │ Creates plans in /Plans/                                      │ │
│  │ Creates approval requests in /Pending_Approval/               │ │
│  │ Executes auto-approved actions                                │ │
│  └───────────────────────────────────────────────────────────────┘ │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
┌─────────────────────────┐  ┌─────────────────────────┐
│   HUMAN-IN-THE-LOOP     │  │      MCP SERVERS        │
│  ┌───────────────────┐  │  │  ┌───────────────────┐  │
│  │ Review approvals  │  │  │  │ Email MCP         │  │
│  │ Move to /Approved │──┼──┼─▶│ LinkedIn MCP      │  │
│  │ Or /Rejected      │  │  │  │ (Playwright)      │  │
│  └───────────────────┘  │  │  └─────────┬─────────┘  │
└─────────────────────────┘  └────────────┼────────────┘
                                          │
                                          ▼
                                ┌─────────────────────────┐
                                │    EXTERNAL ACTIONS     │
                                │  Send Email             │
                                │  Post to LinkedIn       │
                                │  Send WhatsApp          │
                                └─────────────────────────┘
```

---

## Key Features

### ✅ Implemented (Silver Tier)

1. **Multiple Watchers**
   - Gmail Watcher (API-based)
   - WhatsApp Watcher (Playwright-based)
   - File Drop Watcher

2. **Agent Skills**
   - Email Management Skill
   - WhatsApp Management Skill
   - LinkedIn Posting Skill
   - Planning & Task Management Skill
   - Approval Workflow Skill

3. **MCP Servers**
   - Email MCP (Gmail API)
   - LinkedIn MCP (Playwright)

4. **Human-in-the-Loop**
   - Approval request creation
   - Approval threshold enforcement
   - Expiration handling
   - Rejection workflow

5. **Scheduling**
   - Time-based scheduling
   - Weekday-based scheduling
   - Daily briefing generation
   - Weekly audit triggers
   - Scheduled LinkedIn posts

6. **Qwen Reasoning Loop**
   - Comprehensive task prompts
   - Skills context integration
   - Plan creation
   - Approval workflow integration

### 🔧 Optional (Gold Tier)

- Odoo ERP integration
- Multiple MCP servers for different action types
- Cloud deployment
- Work-zone specialization
- A2A (Agent-to-Agent) communication

---

## Approval Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email to known contact | ✅ Yes | - |
| Email to new contact | - | ❌ Always |
| Payment < $50 recurring | ✅ Yes | - |
| Payment > $100 | - | ❌ Always |
| WhatsApp to known contact | ✅ Yes | - |
| LinkedIn scheduled post | ✅ If template | - |
| LinkedIn sales post | - | ❌ Always |

---

## Scheduled Tasks (Default)

| Task | Schedule | Action |
|------|----------|--------|
| Daily CEO Briefing | 8:00 AM daily | Generate briefing |
| Weekly Audit | Monday 7:00 AM | Business audit |
| LinkedIn Post | Monday 10:00 AM | Business update |
| LinkedIn Post | Wednesday 10:00 AM | Industry insight |
| LinkedIn Post | Friday 3:00 PM | Project completion |

---

## Data Flow Example: WhatsApp Invoice Request

```
1. WhatsApp Watcher → Detects "invoice" keyword
   ↓
2. Creates WHATSAPP_client_a.md in /Needs_Action/
   ↓
3. Orchestrator → Detects pending task
   ↓
4. Creates .qwen_prompt.md with skills context
   ↓
5. Qwen Code → Reads task file
   ↓
6. Qwen Code → Reads Company_Handbook.md (rules)
   ↓
7. Qwen Code → Creates PLAN_invoice_client_a.md in /Plans/
   ↓
8. Qwen Code → Creates approval request in /Pending_Approval/
   ↓
9. Human → Reviews and moves to /Approved/
   ↓
10. Orchestrator → Detects approved task
    ↓
11. Email MCP → Sends invoice email
    ↓
12. Qwen Code → Logs action, moves to /Done/, updates Dashboard
```

---

## File Naming Conventions

| Type | Pattern | Example |
|------|---------|---------|
| Email action | `EMAIL_{msg_id}_{timestamp}.md` | `EMAIL_abc123_2026-01-07_10-00-00.md` |
| WhatsApp action | `WHATSAPP_{contact}_{timestamp}.md` | `WHATSAPP_ClientA_2026-01-07_10-00-00.md` |
| Plan file | `PLAN_{description}_{timestamp}.md` | `PLAN_invoice_client_a_2026-01-07_10-00-00.md` |
| Approval request | `APPROVAL_{type}_{target}_{timestamp}.md` | `APPROVAL_EMAIL_client_a_2026-01-07_10-00-00.md` |
| Scheduled task | `SCHEDULED_{id}_{timestamp}.md` | `SCHEDULED_daily_briefing_2026-01-07_08-00-00.md` |
| LinkedIn post | `LINKEDIN_{type}_{timestamp}.md` | `LINKEDIN_post_2026-01-07_10-00-00.md` |

---

## Next Steps (Gold Tier)

To advance to Gold Tier, add:

1. **Odoo ERP Integration**
   - Self-hosted Odoo Community
   - Accounting system integration
   - Invoice generation
   - Payment processing

2. **Additional MCP Servers**
   - Browser MCP for web automation
   - Payment gateway MCP
   - Social media MCP (Twitter/X, Facebook, Instagram)

3. **Advanced Features**
   - Weekly business audit with CEO briefing
   - Error recovery and graceful degradation
   - Comprehensive audit logging
   - Ralph Wiggum persistence loop

4. **Documentation**
   - Architecture documentation
   - Lessons learned
   - Security disclosure

---

*Silver Tier completes the functional assistant. The system can now monitor multiple channels, create plans, request approvals, and execute actions autonomously.*
