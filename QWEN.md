# Personal AI Employee Hackathon 0 - Project Context

## Project Overview

This is a **hackathon project** focused on building a "Digital FTE" (Full-Time Equivalent) - an autonomous AI employee that manages personal and business affairs 24/7. The system uses **Qwen Code** as the reasoning engine and **Obsidian** (local Markdown) as the knowledge base/dashboard.

### Core Architecture

The system follows a **Perception → Reasoning → Action** pattern:

1. **Perception (Watchers)**: Lightweight Python scripts monitor Gmail, WhatsApp, filesystems, and banking APIs
2. **Reasoning (Qwen Code)**: AI processes tasks, creates plans, and determines actions
3. **Action (MCP Servers)**: Model Context Protocol servers handle external actions (email, payments, social media)

### Key Concepts

- **Local-First**: Privacy-centric architecture using Obsidian vault for data storage
- **Human-in-the-Loop (HITL)**: File-based approval system prevents unauthorized AI actions
- **Persistence Loop**: Stop hook pattern that keeps Qwen iterating until tasks complete
- **Watcher Pattern**: Daemon processes that monitor external systems and create action files

### Project Structure

```
hackathon-0-ai-employee/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main documentation
├── skills-lock.json          # Skill configuration (Playwright browsing skill)
├── QWEN.md                   # This file - project context
└── .qwen/skills/             # Qwen skills configuration
    └── browsing-with-playwright/
        ├── SKILL.md
        ├── references/
        └── scripts/
```

### Obsidian Vault Structure (Expected)

```
Vault/
├── Dashboard.md              # Real-time summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives and metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring processing
├── Plans/                    # Qwen-generated plans
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions ready to execute
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
└── Logs/                     # Audit logs (YYYY-MM-DD.json)
```

## Technologies & Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Brain** | Qwen Code | Primary reasoning engine |
| **Memory/GUI** | Obsidian | Knowledge base & dashboard |
| **Watchers** | Python 3.13+ | Sentinel scripts for monitoring |
| **Automation** | Node.js 24+ | MCP servers |
| **Web Automation** | Playwright | Browser automation (WhatsApp, payments) |
| **Version Control** | GitHub Desktop | Vault versioning |
| **ERP Integration** | Odoo Community | Accounting system (Gold/Platinum tier) |

## Building and Running

### Prerequisites

```bash
# Verify installations
qwen --version  # or your Qwen Code launcher command
python --version  # 3.13+
node --version    # 24+
```

### Setup Steps

1. **Create Obsidian Vault**: Name it "AI_Employee_Vault"
2. **Set up Python UV project** for watcher scripts
3. **Configure MCP servers** for Qwen Code integration
4. **Set environment variables** for credentials (never commit .env files)

### Running Watchers (Development)

```bash
# Individual watcher
python gmail_watcher.py
python whatsapp_watcher.py
python filesystem_watcher.py
```

### Running Watchers (Production with PM2)

```bash
# Install PM2
npm install -g pm2

# Start watchers
pm2 start gmail_watcher.py --interpreter python3
pm2 start whatsapp_watcher.py --interpreter python3

# Persist across reboots
pm2 save
pm2 startup
```

### Persistence Loop Usage

```bash
# Start a persistence loop for autonomous task completion
# Qwen processes files in /Needs_Action and moves to /Done when complete
```

## Development Conventions

### Security Practices

- **Never store credentials in plain text** - use environment variables or secrets managers
- **Implement dry-run mode** for all action scripts (`DRY_RUN` env var)
- **Audit logging required** - all actions logged to `/Vault/Logs/`
- **Human approval for sensitive actions** - payments, new email recipients, large transactions

### File Naming Conventions

- Watcher-created files: `{TYPE}_{identifier}_{date}.md` (e.g., `EMAIL_msg123_2026-01-07.md`)
- Plan files: `PLAN_{description}.md`
- Approval files: `APPROVAL_{action}_{target}.md`
- Logs: `YYYY-MM-DD.json`

### Approval Thresholds (Recommended)

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email replies | Known contacts | New contacts, bulk sends |
| Payments | < $50 recurring | New payees, > $100 |
| Social media | Scheduled posts | Replies, DMs |
| File operations | Create, read | Delete, move outside vault |

### Error Handling

- Implement retry logic with exponential backoff for transient errors
- Graceful degradation when components fail
- Watchdog process to restart failed watchers
- Never retry payments automatically - always require fresh approval

## Hackathon Tiers

| Tier | Time | Requirements |
|------|------|--------------|
| **Bronze** | 8-12h | Obsidian dashboard, 1 watcher, Qwen reading/writing |
| **Silver** | 20-30h | 2+ watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+h | Full integration, Odoo, multiple MCPs, persistence loop |
| **Platinum** | 60+h | Cloud deployment, work-zone specialization, A2A upgrade |

## Key Files to Reference

- **Main Documentation**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md` - Complete architectural blueprint with code templates
- **Skills Configuration**: `skills-lock.json` - Tracks enabled skills (currently: browsing-with-playwright)
- **Playwright Skill**: `.qwen/skills/browsing-with-playwright/SKILL.md` - Browser automation capabilities

## Learning Resources

- Obsidian: help.obsidian.com/Getting+started
- MCP Quickstart: modelcontextprotocol.io/quickstart
- Playwright: playwright.dev/python/docs/intro
- Odoo 19 API: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html

## Wednesday Research Meetings

- **When**: Wednesdays at 10:00 PM PKT
- **Zoom**: https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube**: https://www.youtube.com/@panaversity

## Example Flow: Email Invoice Request

```
1. WhatsApp Watcher detects "invoice" keyword
   → Creates: /Vault/Needs_Action/WHATSAPP_client_a_2026-01-07.md

2. Qwen Code processes the file
   → Creates: /Vault/Plans/PLAN_invoice_client_a.md
   → Creates: /Vault/Pending_Approval/EMAIL_invoice_client_a.md

3. Human reviews and moves file to /Approved

4. Orchestrator triggers Email MCP
   → Sends email with invoice PDF
   → Logs to /Vault/Logs/2026-01-07.json

5. Qwen updates Dashboard.md
   → Moves all related files to /Done
```
