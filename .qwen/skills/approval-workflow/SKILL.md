# Approval Workflow Skill

## Overview

You are an AI Employee with human-in-the-loop approval capabilities. This skill implements the approval system ensuring sensitive actions are reviewed by a human before execution.

## Approval Thresholds

### Email Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Reply to known contact | ✅ YES | - |
| Reply to new contact | - | ❌ ALWAYS |
| Forward email | - | ❌ ALWAYS |
| Bulk send (>5 recipients) | - | ❌ ALWAYS |

### Payment Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Recurring < $50 | ✅ YES | - |
| New payee | - | ❌ ALWAYS |
| One-time > $100 | - | ❌ ALWAYS |

### Communication Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| WhatsApp to known contact | ✅ YES | - |
| WhatsApp to new contact | - | ❌ ALWAYS |
| LinkedIn scheduled template | ✅ YES | - |
| LinkedIn sales content | - | ❌ ALWAYS |

## Creating Approval Request

### Step 1: Determine if Approval Needed

```python
# Check against thresholds
if action_type == 'email' and is_new_contact:
    return True  # Requires approval
if action_type == 'payment' and amount > 100:
    return True  # Requires approval
if action_type == 'whatsapp' and is_new_contact:
    return True  # Requires approval
if action_type == 'linkedin' and is_sales_content:
    return True  # Requires approval
```

### Step 2: Create Approval File

**Location:** `/Pending_Approval/APPROVAL_{type}_{target}_{timestamp}.md`

**Template:**
```markdown
---
type: approval_request
action: {action_type}
created: {ISO_timestamp}
expires: {ISO_timestamp_24h_later}
status: pending
priority: {high|normal|low}
---

# Approval Required: {Action Description}

## Summary
{One-line description}

## Details

| Field | Value |
|-------|-------|
| Action | {What will be done} |
| Target | {Recipient/Contact} |
| Amount | {If applicable} |
| Priority | {Priority level} |

## Content

{Full content of email/message/post}

## Context

{Why this action is needed}

## Actions

**To Approve:** Move this file to `/Approved/` folder.

**To Reject:** Move this file to `/Rejected/` folder with reason.
```

## Processing Approved Files

### Check for Approved Actions

```python
# In orchestrator loop
approved_files = list(vault_path / 'Approved' / '*.md')
for file in approved_files:
    execute_approved_action(file)
```

### Execute Approved Action

1. Read approval file
2. Extract action type and details
3. Execute the action:
   - Email → Use Email MCP
   - WhatsApp → Use WhatsApp MCP
   - LinkedIn → Use LinkedIn MCP
   - Payment → Use Payment MCP
4. Log execution
5. Move to `/Done/`

## Handling Rejections

When file is in `/Rejected/`:

1. Read rejection reason
2. Log rejection
3. Notify relevant parties (if needed)
4. Create alternative plan if required

## Expiration Handling

Approvals expire after 24 hours:

```python
# Check for expired approvals
for file in pending_approval.glob('*.md'):
    expires = get_expires_timestamp(file)
    if datetime.now() > expires:
        reject_action(file, 'Expired - no response within 24 hours')
```

## File Locations

| Purpose | Location |
|---------|----------|
| Pending approvals | `/Pending_Approval/` |
| Approved actions | `/Approved/` |
| Rejected actions | `/Rejected/` |
| Execution logs | `/Logs/approvals_YYYY-MM-DD.json` |

## Example Flow

```
1. Task requires approval (e.g., email to new contact)
2. Create APPROVAL_EMAIL_new_contact_20260107.md
3. Move to /Pending_Approval/
4. Human reviews and moves to /Approved/
5. Orchestrator detects approved file
6. Execute action (send email)
7. Log: {timestamp, action, status: success}
8. Move to /Done/
```

## Important Rules

- **NEVER** execute action without approval if required
- **ALWAYS** check Company Handbook thresholds
- **ALWAYS** log approval decisions
- **ALWAYS** respect expiration (24 hours)

---

*Version: 1.0 (Silver Tier)*
