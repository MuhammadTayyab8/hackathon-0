# Planning & Task Management Skill

## Overview

This skill enables the AI Employee to create structured plans for multi-step tasks, track progress, and ensure completion. This is the core reasoning capability that transforms the AI from reactive to proactive.

## Capabilities

### 1. Create Task Plan

**When to use:** When processing any task from `/Needs_Action/`

**Process:**
1. Read task file from `/Needs_Action/`
2. Understand the objective
3. Break down into actionable steps
4. Identify required approvals
5. Create plan file in `/Plans/`

**Plan Template:**
```markdown
---
created: 2026-01-07T10:30:00Z
task_type: {email_reply | whatsapp_response | linkedin_post | file_processing}
status: in_progress
priority: {high | normal | low}
estimated_steps: 5
requires_approval: true
---

# Plan: {Task Description}

## Objective
Clear statement of what needs to be accomplished.

## Context
- **Source:** {Original file name}
- **From:** {Sender/Contact}
- **Received:** {Timestamp}
- **Priority:** {Priority level}

## Steps

- [ ] Step 1: Read and understand the request
- [ ] Step 2: Gather necessary information
- [ ] Step 3: Draft response/action
- [ ] Step 4: Check against Company Handbook rules
- [ ] Step 5: Create approval request (if needed)
- [ ] Step 6: Execute action (after approval)
- [ ] Step 7: Log action taken
- [ ] Step 8: Move to /Done/ and update Dashboard

## Required Resources
- Company_Handbook.md (for rules)
- Business_Goals.md (for context)
- Previous similar tasks (for reference)

## Approval Requirements
| Action | Approval Needed | Threshold |
|--------|-----------------|-----------|
| Email reply | If new contact | First-time sender |
| Payment | Always | Any amount |
| LinkedIn post | If sales content | Promotional |

## Risks & Mitigations
| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Wrong recipient | Low | Double-check email |
| Incorrect info | Medium | Verify with source |

## Notes
Space for additional observations during execution.

---

## Execution Log

| Timestamp | Step | Status | Notes |
|-----------|------|--------|-------|
| | | | |
```

### 2. Track Plan Progress

**When to use:** During task execution

**Process:**
1. Update plan file after each step
2. Mark completed steps with `[x]`
3. Add execution log entries
4. Flag blockers immediately

**Status Values:**
- `pending`: Not started
- `in_progress`: Currently working
- `blocked`: Waiting for approval/info
- `completed`: All steps done
- `rejected`: Task cancelled

### 3. Multi-Step Task Orchestration

**When to use:** Complex tasks requiring multiple actions

**Example: Invoice Request Flow**

```markdown
# Plan: Process Invoice Request

## Objective
Generate and send invoice to client who requested via WhatsApp.

## Steps

- [x] Step 1: Read WhatsApp message
- [x] Step 2: Identify client (Client A)
- [x] Step 3: Look up rate from Business_Goals.md ($1,500/month)
- [x] Step 4: Generate invoice PDF
- [ ] Step 5: Create email draft with invoice
- [ ] Step 6: Request approval for email send
- [ ] Step 7: Send email (after approval)
- [x] Step 8: Log transaction
- [ ] Step 9: Move to /Done/
```

### 4. Create Approval Request

**When to use:** When task requires human approval

**Process:**
1. Identify approval requirement from Company Handbook
2. Create approval file in `/Pending_Approval/`
3. Include all necessary details
4. Wait for human action

**Approval Request Template:**
```markdown
---
type: approval_request
action: {email_send | payment | whatsapp_send | linkedin_post}
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
status: pending
priority: normal
---

# Approval Required: {Action Description}

## Details
- **Action:** {What will be done}
- **Target:** {Recipient/Contact}
- **Content:** {Message/Email body}
- **Amount:** {If payment, include amount}

## Context
{Why this action is needed}

## Risk Assessment
- New contact: No
- Sensitive info: No
- Financial: Yes/No
- Irreversible: Yes/No

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder with reason.

## To Request Changes
Add comment to file and move back to `/Pending_Approval/`.
```

### 5. Update Dashboard

**When to use:** After any task state change

**Dashboard Updates:**
- Pending task count
- Recent activity
- Approval queue status
- Completed tasks today

**Process:**
1. Read current Dashboard.md
2. Update relevant sections
3. Write back with new timestamp

### 6. Archive Completed Tasks

**When to use:** When all plan steps are complete

**Process:**
1. Verify all steps marked complete
2. Move plan file to `/Done/Plans/`
3. Move action file to `/Done/`
4. Update Dashboard
5. Log completion

## Plan Templates by Task Type

### Email Reply Plan

```markdown
---
task_type: email_reply
requires_approval: true
---

## Steps
- [ ] Read email from /Needs_Action/
- [ ] Identify sender and intent
- [ ] Check if sender is known contact
- [ ] Draft reply following Company Handbook
- [ ] Create approval request
- [ ] Send after approval
- [ ] Archive email
```

### WhatsApp Response Plan

```markdown
---
task_type: whatsapp_response
requires_approval: false
---

## Steps
- [ ] Read WhatsApp message
- [ ] Check for priority keywords
- [ ] Draft response (concise, professional)
- [ ] Send if known contact
- [ ] Request approval if new contact
- [ ] Log conversation
```

### LinkedIn Post Plan

```markdown
---
task_type: linkedin_post
requires_approval: true
---

## Steps
- [ ] Check Content_Calendar.md
- [ ] Generate post content
- [ ] Add relevant hashtags
- [ ] Create approval request
- [ ] Post after approval
- [ ] Track engagement metrics
```

### File Processing Plan

```markdown
---
task_type: file_processing
requires_approval: false
---

## Steps
- [ ] Read file from /Needs_Action/
- [ ] Determine file type and purpose
- [ ] Process according to type
- [ ] Archive or respond as needed
- [ ] Update Dashboard
```

## Error Handling

### Blocked Tasks

**When:** Waiting for approval > 24 hours

**Action:**
1. Create reminder file
2. Flag in Dashboard
3. Optionally send reminder to human

### Failed Steps

**When:** Step execution fails

**Action:**
1. Log error in plan
2. Retry up to 3 times
3. If still failing, mark as blocked
4. Create alert file

### Plan Deviations

**When:** Original plan doesn't work

**Action:**
1. Document deviation in Notes
2. Adjust remaining steps
3. Continue execution

## Integration Points

- **All Watchers**: Create tasks that need plans
- **Orchestrator**: Triggers plan creation
- **Approval Workflow**: Requests and tracks approvals
- **Dashboard**: Shows plan status

## File Locations

| Purpose | Location |
|---------|----------|
| Active plans | `/Plans/PLAN_*.md` |
| Completed plans | `/Done/Plans/` |
| Approval requests | `/Pending_Approval/APPROVAL_*.md` |
| Approved actions | `/Approved/*.md` |
| Rejected tasks | `/Rejected/*.md` |

---

*Version: 1.0 | Silver Tier*
