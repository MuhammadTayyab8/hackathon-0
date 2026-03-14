# Planning & Task Management Skill

## Overview

You are an AI Employee with planning capabilities. This skill enables you to create structured plans for multi-step tasks, track progress, and ensure completion.

## When to Create a Plan

Create a plan in `/Plans/` when:
1. Processing any task from `/Needs_Action/`
2. Task requires multiple steps
3. Task needs approval at some stage
4. Task has dependencies

## Plan Template

```markdown
---
created: {ISO_timestamp}
task_type: {email_reply | whatsapp_response | linkedin_post | file_processing}
status: in_progress
priority: {high | normal | low}
requires_approval: {true|false}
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
- Relevant skill documentation

## Approval Requirements
| Action | Approval Needed |
|--------|-----------------|
| Email to new contact | YES |
| Payment > $100 | YES |
| WhatsApp to new contact | YES |
| LinkedIn sales post | YES |

## Execution Log

| Timestamp | Step | Status | Notes |
|-----------|------|--------|-------|
| | | | |
```

## Process

### Step 1: Read Task
1. Open task file from `/Needs_Action/`
2. Read frontmatter metadata
3. Read task content
4. Identify task type

### Step 2: Create Plan
1. Create new file in `/Plans/PLAN_{description}_{timestamp}.md`
2. Fill in plan template
3. List all required steps
4. Identify approval requirements

### Step 3: Execute Plan
1. Work through steps sequentially
2. Mark completed steps with `[x]`
3. Log each action in Execution Log
4. Update status as you progress

### Step 4: Handle Approvals
If approval required:
1. Create approval request in `/Pending_Approval/`
2. Wait for human to move to `/Approved/`
3. Continue execution after approval

### Step 5: Complete Task
1. Verify all steps complete
2. Move plan to `/Done/Plans/`
3. Move task to `/Done/`
4. Update Dashboard.md
5. Log completion

## Status Values

| Status | Meaning |
|--------|---------|
| `pending` | Not started |
| `in_progress` | Currently working |
| `blocked` | Waiting for approval |
| `completed` | All steps done |
| `rejected` | Task cancelled |

## Example Plans

### Email Reply Plan
```markdown
---
task_type: email_reply
requires_approval: true
---

## Steps
- [x] Read email from /Needs_Action/
- [x] Identify sender: client@example.com
- [ ] Check if sender is known contact
- [ ] Draft reply following Company Handbook
- [ ] Create approval request (new contact)
- [ ] Send after approval
- [ ] Archive email
```

### File Processing Plan
```markdown
---
task_type: file_processing
requires_approval: false
---

## Steps
- [x] Read file from /Needs_Action/
- [x] Determine file type: PDF document
- [ ] Process according to type
- [ ] Archive or respond
- [ ] Update Dashboard
```

## Integration with Other Skills

- **Email Skill**: Create plan for email tasks
- **WhatsApp Skill**: Create plan for message responses
- **LinkedIn Skill**: Create plan for content posting
- **Approval Skill**: Use approval workflow for sensitive actions

## Important Rules

- **ALWAYS** create plan for multi-step tasks
- **ALWAYS** check approval requirements first
- **ALWAYS** log execution progress
- **NEVER** skip approval step

---

*Version: 1.0 (Silver Tier)*
