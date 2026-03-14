# AI Employee Skills - Silver Tier

## Overview

This document indexes all Agent Skills available to the AI Employee. Each skill defines capabilities, rules, and integration points for autonomous task execution.

**Version:** 1.0 (Silver Tier)  
**Last Updated:** 2026-01-07

---

## Available Skills

| Skill | File | Purpose |
|-------|------|---------|
| 📧 Email Management | `email-management.md` | Read, compose, send, and organize emails |
| 💬 WhatsApp Management | `whatsapp-management.md` | Monitor and respond to WhatsApp messages |
| 💼 LinkedIn Posting | `linkedin-posting.md` | Create and post business content on LinkedIn |
| 📋 Planning & Task Management | `planning-task-management.md` | Create plans, track progress, ensure completion |
| ✅ Approval Workflow | `approval-workflow.md` | Human-in-the-loop approval system |

---

## Skill Usage Pattern

### 1. Trigger
Watcher or Orchestrator detects task requiring skill

### 2. Load
Qwen Code reads relevant skill documentation

### 3. Execute
Skill capabilities applied to complete task

### 4. Log
Action logged, Dashboard updated

---

## How Qwen Code Uses Skills

When processing a task, Qwen Code should:

1. **Identify Required Skill**
   - Email task → Email Management Skill
   - WhatsApp message → WhatsApp Management Skill
   - Social media → LinkedIn Posting Skill
   - Complex task → Planning & Task Management Skill
   - Sensitive action → Approval Workflow Skill

2. **Read Skill Documentation**
   - Review capabilities
   - Check rules and thresholds
   - Follow templates

3. **Apply Skill Rules**
   - Check approval requirements
   - Follow Company Handbook
   - Use correct templates

4. **Execute Action**
   - Create plan if multi-step
   - Request approval if needed
   - Execute via MCP if approved

5. **Document**
   - Update plan file
   - Log action
   - Update Dashboard

---

## Skill Integration Map

```
┌─────────────────────────────────────────────────────────────┐
│                      WATCHERS                               │
│  Gmail │ WhatsApp │ File │ LinkedIn                         │
└───────────┬──────────┬────────┬─────────────────────────────┘
            │          │        │
            ▼          ▼        ▼
┌─────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR                              │
│  Detects tasks, triggers Qwen Code with skill context       │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    QWEN CODE                                │
│  Loads relevant skill, processes task per skill rules       │
│                                                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │ Email Skill  │ │ WhatsApp     │ │ LinkedIn     │        │
│  │              │ │ Skill        │ │ Skill        │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│                                                             │
│  ┌──────────────┐ ┌──────────────┐                         │
│  │ Planning     │ │ Approval     │                         │
│  │ Skill        │ │ Workflow     │                         │
│  └──────────────┘ └──────────────┘                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                     MCP SERVERS                             │
│  Email MCP │ WhatsApp MCP │ LinkedIn MCP                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Company Handbook Integration

All skills must follow rules in `Company_Handbook.md`:

- Communication tone and style
- Financial approval thresholds
- Security and privacy rules
- Escalation procedures

---

## Dashboard Integration

Each skill updates Dashboard.md with relevant metrics:

| Skill | Dashboard Section | Metrics |
|-------|-------------------|---------|
| Email | Email Stats | Pending, Sent, Awaiting Approval |
| WhatsApp | Message Stats | Unread, Replied, Awaiting Approval |
| LinkedIn | Social Stats | Posts, Engagement, Scheduled |
| Planning | Task Stats | Active Plans, Completed, Blocked |
| Approval | Approval Queue | Pending, Approved, Rejected |

---

## Logging Requirements

All skill actions must be logged to `/Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "skill": "email_management",
  "action": "email_send",
  "target": "client@example.com",
  "status": "success",
  "approval_required": true,
  "approved_by": "human",
  "duration_ms": 1500
}
```

---

## Error Handling by Skill

| Skill | Retry Policy | Escalation |
|-------|--------------|------------|
| Email | 3 attempts, exponential backoff | Flag for manual send |
| WhatsApp | 2 attempts, 30s delay | Flag for manual send |
| LinkedIn | 2 attempts, 60s delay | Save draft, alert |
| Planning | N/A (internal) | Create blocker alert |
| Approval | N/A (manual step) | Expiration notice |

---

## Skill Development Guidelines

When adding new skills:

1. Create new `.md` file in `/skills/`
2. Follow existing skill template
3. Define clear capabilities and boundaries
4. Specify approval requirements
5. Document integration points
6. Add logging requirements
7. Update this index file

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-07 | Initial Silver Tier skills |

---

*For skill documentation, see individual skill files in `/skills/`*
