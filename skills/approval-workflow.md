# Approval Workflow Skill

## Overview

This skill implements the Human-in-the-Loop (HITL) approval system. It ensures sensitive actions are reviewed by a human before execution, following the Company Handbook rules.

## Approval Thresholds

### Email Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Reply to known contact | ✅ Yes | - |
| Reply to new contact | - | ❌ Always |
| Forward email | - | ❌ Always |
| Bulk send (>5 recipients) | - | ❌ Always |
| Invoice email | ✅ If template | ❌ If custom |

### Payment Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Recurring < $50 | ✅ Yes | - |
| Recurring > $50 | - | ❌ Always |
| New payee | - | ❌ Always |
| One-time > $100 | - | ❌ Always |
| One-time < $50 | ✅ If known | ❌ If unknown |

### Communication Actions

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| WhatsApp to known contact | ✅ Yes | - |
| WhatsApp to new contact | - | ❌ Always |
| LinkedIn post (scheduled) | ✅ If template | - |
| LinkedIn post (sales) | - | ❌ Always |
| LinkedIn comment/reply | - | ❌ Always |

### File Operations

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Create file | ✅ Yes | - |
| Read file | ✅ Yes | - |
| Move within vault | ✅ Yes | - |
| Delete file | - | ❌ Always |
| Move outside vault | - | ❌ Always |

## Workflow States

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Pending_Action  │ ──▶ │ Human Review     │ ──▶ │ Approved        │
│                 │     │                  │     │                 │
│                 │     │                  │     │ Auto-execute    │
│                 │     │                  │     │                 │
│                 │     │                  │     │ Rejected        │
│                 │     │                  │     │ Log & discard   │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

## Creating Approval Requests

### Step 1: Determine if Approval Needed

```python
def requires_approval(action_type, context):
    if action_type == 'email_send':
        if context['is_new_contact']:
            return True
        if context['recipient_count'] > 5:
            return True
        return False
    
    if action_type == 'payment':
        if context['is_new_payee']:
            return True
        if context['amount'] > 100:
            return True
        return False
    
    if action_type == 'whatsapp_send':
        return context['is_new_contact']
    
    if action_type == 'linkedin_post':
        return context['is_sales_content']
    
    return False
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
priority: {high | normal | low}
---

# Approval Required: {Action Description}

## Summary
{One-line description of what needs approval}

## Details

| Field | Value |
|-------|-------|
| Action | {What will be done} |
| Target | {Recipient/Contact/Payee} |
| Amount | {If applicable} |
| Due | {If time-sensitive} |

## Content

{Full content of email/message/post}

## Context

{Why this action is needed, background}

## Risk Assessment

- [ ] New contact/recipient
- [ ] Contains sensitive information
- [ ] Financial transaction
- [ ] Irreversible action
- [ ] Time-sensitive

## Company Handbook Rules Applied

1. {Rule 1}
2. {Rule 2}

## Recommendation

{AI's recommendation: Approve/Reject/Modify}

## Actions

**To Approve:** Move this file to `/Approved/` folder.

**To Reject:** Move this file to `/Rejected/` folder and add reason.

**To Modify:** Edit this file and move back to `/Pending_Approval/` for review.

---

## Decision Log

| Timestamp | Action | By | Notes |
|-----------|--------|----|-------|
| | | | |
```

## Processing Approved Files

### Step 1: Monitor Approved Folder

```python
def get_approved_tasks():
    approved_folder = vault_path / 'Approved'
    return list(approved_folder.glob('*.md'))
```

### Step 2: Execute Approved Action

```python
def execute_approved(file_path):
    content = read_file(file_path)
    metadata = parse_frontmatter(content)
    
    action = metadata['action']
    
    if action == 'email_send':
        send_email_mcp(metadata)
    elif action == 'payment':
        process_payment_mcp(metadata)
    elif action == 'whatsapp_send':
        send_whatsapp_mcp(metadata)
    elif action == 'linkedin_post':
        post_linkedin_mcp(metadata)
    
    log_action(metadata)
    move_to_done(file_path)
```

### Step 3: Log and Archive

**Log Entry:**
```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "action_type": "email_send",
  "target": "client@example.com",
  "approval_status": "approved",
  "approved_at": "2026-01-07T10:25:00Z",
  "executed_at": "2026-01-07T10:30:00Z",
  "result": "success"
}
```

## Handling Rejections

### Process

1. Human moves file to `/Rejected/`
2. Add rejection reason
3. Log rejection
4. Notify relevant parties (if needed)
5. Archive in `/Done/Rejected/`

**Rejection Template:**
```markdown
---
type: rejection
original_action: {action_type}
rejected_at: {ISO_timestamp}
reason: {Rejection reason}
---

# Rejected: {Action Description}

## Original Request
{Link to or summary of original request}

## Rejection Reason

{Why this was rejected}

## Follow-up Required
- [ ] Notify requester
- [ ] Create alternative plan
- [ ] Document learning
```

## Expiration Handling

### When Approval Expires (>24 hours)

1. Move to `/Rejected/` with "Expired" status
2. Create reminder for human review
3. Log expiration

**Expiration Notice:**
```markdown
---
type: expiration_notice
original_approval: {file_name}
expired_at: {ISO_timestamp}
---

# Approval Expired

The following approval request has expired:

- **File:** {file_name}
- **Action:** {action_type}
- **Created:** {created_at}
- **Expired:** {expired_at}

## Next Steps

- Review if action is still needed
- Create new approval request if required
```

## Emergency Approval Bypass

### When Human Unavailable

For time-sensitive actions when human is unavailable:

1. Create `EMERGENCY_{action}.md` file
2. Document urgency
3. Attempt contact via all channels
4. If no response and critical, flag for post-action review
5. Log everything

**Only for:**
- Critical client communications
- Time-sensitive payments (late fees)
- System alerts requiring immediate action

## File Locations

| Purpose | Location |
|---------|----------|
| Pending approvals | `/Pending_Approval/APPROVAL_*.md` |
| Approved actions | `/Approved/*.md` |
| Rejected actions | `/Rejected/*.md` |
| Expired approvals | `/Rejected/EXPIRED_*.md` |
| Approval logs | `/Logs/approvals_YYYY-MM-DD.json` |

## Integration Points

- **Planning Skill**: Creates approval requests
- **All Action Skills**: Check approval before executing
- **Orchestrator**: Monitors Approved folder
- **Dashboard**: Shows approval queue status

## Metrics to Track

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Avg approval time | < 4 hours | > 24 hours |
| Approval rate | > 80% | < 50% |
| Expiration rate | < 5% | > 20% |
| Rejection rate | < 10% | > 30% |

---

*Version: 1.0 | Silver Tier*
