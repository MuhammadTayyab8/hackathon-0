# Silver Tier - Testing Guide

## Prerequisites

Before testing, ensure you have:

- [ ] Python 3.13+ installed
- [ ] UV package manager installed
- [ ] Playwright installed: `playwright install`
- [ ] Qwen Code installed and accessible
- [ ] All Silver Tier files implemented
- [ ] Bronze Tier tests passing

---

## Setup Steps

### Step 1: Install Dependencies

```bash
cd D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee

# Sync dependencies (includes Playwright)
uv sync

# Install Playwright browsers
.venv\Scripts\activate
playwright install
```

### Step 2: Verify Structure

```
hackathon-0-ai-employee/
├── skills/
│   ├── SKILLS.md
│   ├── email-management.md
│   ├── whatsapp-management.md
│   ├── linkedin-posting.md
│   ├── planning-task-management.md
│   └── approval-workflow.md
├── src/
│   ├── base_watcher.py
│   ├── file_watcher.py
│   ├── gmail_watcher.py
│   ├── whatsapp_watcher.py
│   ├── orchestrator.py
│   ├── approval_workflow.py
│   └── scheduler.py
├── mcp/
│   ├── email_server.py
│   └── linkedin_server.py
├── vault/
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── Business_Goals.md
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Plans/
│   ├── Pending_Approval/
│   ├── Approved/
│   ├── Rejected/
│   └── Done/
└── docs/silver/
    ├── whatsintier.md
    └── test.md
```

---

## Test 1: WhatsApp Watcher

### Setup

```bash
# Authenticate WhatsApp (one-time)
cd D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\src
python whatsapp_watcher.py --vault ../vault --auth
```

**What happens:**
- Browser opens with WhatsApp Web
- Scan QR code with your phone
- Session saved for future use

### Test Execution

```bash
# Start WhatsApp Watcher
python whatsapp_watcher.py --vault ../vault --interval 30
```

**Expected Output:**
```
INFO - WhatsAppWatcher - Starting WhatsAppWatcher
INFO - WhatsAppWatcher - Vault path: D:\...\vault
INFO - WhatsAppWatcher - Session path: D:\...\vault\.whatsapp_session
INFO - WhatsAppWatcher - Check interval: 30s
```

### Verify

1. Send a WhatsApp message to yourself with keyword "urgent"
2. Watch for detection in logs
3. Check `/vault/Needs_Action/` for new `WHATSAPP_*.md` file

**Expected Action File:**
```markdown
---
type: whatsapp
contact: Your Name
priority: high
created: 2026-01-07T10:00:00
---

## Message Details
- **From:** Your Name
- **Priority:** HIGH
- **Keywords:** Yes (urgent detected)

## Message Content
This is an urgent test message
```

**✅ Test Passed** if action file created with priority flag.

---

## Test 2: Approval Workflow

### Setup

Ensure you have a task in `/Needs_Action/` from Test 1.

### Test Execution

```bash
# Start Orchestrator
python orchestrator.py --vault ../vault --interval 10
```

### Verify

1. Check `/vault/.qwen_prompt.md` was created
2. Check `/vault/Plans/` for new plan file
3. Check `/vault/Pending_Approval/` for approval request

**Expected Plan File:**
```markdown
---
task_type: whatsapp_response
requires_approval: true
---

# Plan: Respond to WhatsApp Message

## Steps
- [x] Read WhatsApp message
- [ ] Check if contact is known
- [ ] Draft response
- [ ] Request approval (new contact)
- [ ] Send after approval
```

**Expected Approval Request:**
```markdown
---
type: approval_request
action: whatsapp
status: pending
---

# Approval Required: WhatsApp Response

## Details
- **Action:** whatsapp_send
- **Target:** Your Name
- **Priority:** HIGH

## To Approve
Move this file to `/Approved/` folder.
```

**✅ Test Passed** if plan and approval request created.

---

## Test 3: Manual Approval and Execution

### Setup

Use the approval request from Test 2.

### Test Execution

1. **Manually approve:** Move approval file from `/Pending_Approval/` to `/Approved/`

2. **Orchestrator detects approval:**
```bash
# Orchestrator should be running
# Watch logs for execution
```

### Verify

1. Check `/vault/Logs/` for execution log
2. Check `/vault/Done/` for moved files
3. Check Dashboard.md updated

**✅ Test Passed** if files moved to Done and Dashboard updated.

---

## Test 4: Scheduler

### Test Execution

```bash
# Check and run scheduled tasks
python scheduler.py --vault ../vault --check
```

### Verify

**Expected Output:**
```
Triggered X task(s):
  - daily_briefing: generate_briefing
  - linkedin_post_monday: linkedin_post
```

**Check `/vault/Plans/` for scheduled task files:**
- `SCHEDULED_daily_briefing_*.md`
- `SCHEDULED_linkedin_post_*.md`

**✅ Test Passed** if scheduled task files created.

---

## Test 5: Email MCP Server (Dry Run)

### Setup

```bash
# Install Gmail dependencies (optional for testing)
uv pip install google-auth google-auth-oauthlib google-api-python-client
```

### Test Execution

```bash
# Run Email MCP in dry-run mode
python mcp/email_server.py --dry-run
```

### Verify

**Expected Output:**
```
INFO - EmailMCP - [DRY RUN] Would send email to test@example.com
INFO - EmailMCP - [DRY RUN] Subject: Test Email
```

**✅ Test Passed** if dry-run email logged.

---

## Test 6: LinkedIn MCP Server (Dry Run)

### Test Execution

```bash
# Run LinkedIn MCP in dry-run mode
python mcp/linkedin_server.py --dry-run
```

### Verify

**Expected Output:**
```
INFO - LinkedInMCP - [DRY RUN] Would post to LinkedIn
INFO - LinkedInMCP - [DRY RUN] Content: Test post from LinkedIn MCP...
```

**✅ Test Passed** if dry-run post logged.

---

## Test 7: Full End-to-End Flow

### Scenario: Client sends WhatsApp message requesting invoice

**Step 1: Simulate WhatsApp Message**
```bash
# Manually create WhatsApp action file
cat > vault/Needs_Action/WHATSAPP_test_client_20260107_100000.md << 'EOF'
---
type: whatsapp
contact: Test Client
priority: high
created: 2026-01-07T10:00:00
---

## Message Content

Hi, can you send me the invoice for January?
EOF
```

**Step 2: Start Orchestrator**
```bash
python orchestrator.py --vault ../vault --interval 10
```

**Step 3: Verify Plan Created**
Check `/vault/Plans/` for `PLAN_invoice_test_client_*.md`

**Step 4: Verify Approval Request**
Check `/vault/Pending_Approval/` for approval file

**Step 5: Manually Approve**
Move approval file to `/Approved/`

**Step 6: Verify Execution**
- Check logs in `/vault/Logs/`
- Check files moved to `/Done/`
- Check Dashboard updated

**✅ Test Passed** if complete flow executed successfully.

---

## Test 8: Skills Integration

### Test Each Skill

```bash
# Read skills and verify Qwen prompt references them
cat vault/.qwen_prompt.md | grep -A 5 "Available Skills"
```

**Expected Output:**
```
## Available Skills

1. **Email Management** (`email-management.md`) - For email tasks
2. **WhatsApp Management** (`whatsapp-management.md`) - For WhatsApp messages
3. **LinkedIn Posting** (`linkedin-posting.md`) - For social media posts
4. **Planning & Task Management** (`planning-task-management.md`) - For all multi-step tasks
5. **Approval Workflow** (`approval-workflow.md`) - For sensitive actions requiring approval
```

**✅ Test Passed** if all skills referenced in prompt.

---

## Expected Results Summary

| Test | Expected Outcome |
|------|------------------|
| WhatsApp Watcher | Action file created with priority detection |
| Approval Workflow | Plan + approval request created |
| Manual Approval | Files executed and moved to Done |
| Scheduler | Scheduled task files created |
| Email MCP | Dry-run email logged |
| LinkedIn MCP | Dry-run post logged |
| End-to-End | Complete flow from message to completion |
| Skills Integration | All skills referenced in prompts |

---

## Troubleshooting

### Issue: WhatsApp Watcher fails to authenticate

**Solution:**
- Ensure Chrome/Chromium is installed
- Run `playwright install` to install browsers
- Check internet connection
- Try running with `--headless false` to see browser

### Issue: No approval request created

**Solution:**
- Check Company_Handbook.md approval thresholds
- Verify task type is correctly identified
- Check orchestrator logs for errors

### Issue: Scheduler doesn't trigger tasks

**Solution:**
- Check system time matches scheduled time
- Verify `schedules.json` has correct format
- Check `last_run` timestamps

### Issue: MCP servers not found

**Solution:**
- Ensure running from project root
- Check Python path includes `mcp/` folder
- Install MCP dependencies: `uv pip install fastmcp`

---

## Clean Up

After testing:

```bash
# Remove test files
rm vault/Needs_Action/WHATSAPP_test_*.md
rm vault/Plans/PLAN_test_*.md
rm vault/Plans/SCHEDULED_*.md
rm vault/Pending_Approval/APPROVAL_*.md
rm vault/Approved/*.md
rm vault/.qwen_prompt.md
```

---

## Success Criteria

Silver Tier is **complete and working** when:

- [x] WhatsApp Watcher detects messages with keywords
- [x] Gmail Watcher can read emails (with credentials)
- [x] Orchestrator creates comprehensive prompts with skills
- [x] Plans are created for multi-step tasks
- [x] Approval requests created for sensitive actions
- [x] Approved tasks are executed
- [x] Scheduler triggers time-based tasks
- [x] Dashboard is updated with current status
- [x] All actions logged to `/Logs/`
- [x] Email MCP can send emails (dry-run or real)
- [x] LinkedIn MCP can post (dry-run or real)

---

*Congratulations! Silver Tier complete. Ready for Gold Tier integration.*
