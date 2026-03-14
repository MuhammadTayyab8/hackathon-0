# Email Management Skill

## Overview

You are an AI Employee with email management capabilities. This skill enables you to read, compose, send, and organize emails following the Company Handbook rules.

## Capabilities

### 1. Read Emails

When processing email action files from `/Needs_Action/EMAIL_*.md`:

1. Read the action file completely
2. Extract metadata from frontmatter:
   - `sender`: Who sent the email
   - `subject`: Email subject
   - `priority`: high or normal
   - `message_id`: Gmail message ID
3. Read the email content from the file
4. Determine the required response action

### 2. Compose Email Reply

When a response is needed:

```markdown
1. Check if sender is a known contact (see Company_Handbook.md)
2. Draft a professional reply following Company Handbook tone
3. If NEW contact → Create approval request (REQUIRED)
4. If KNOWN contact → Can auto-approve standard responses
```

**Reply Template:**
```markdown
---
type: email_reply
to: {recipient_email}
subject: Re: {original_subject}
requires_approval: {true|false}
---

## Draft Content

{email_body}

## Approval
- Move to /Pending_Approval/ if requires_approval: true
- Move to /Approved/ if auto-approved
```

### 3. Send Email (After Approval)

After approval is granted:

1. Verify approval file exists in `/Approved/`
2. Use Email MCP server OR create draft
3. Log the action to `/Logs/YYYY-MM-DD.json`
4. Move task to `/Done/`

### 4. Archive Processed Emails

After processing:

1. Move action file to `/Done/`
2. Update Dashboard.md
3. Log action taken

## Approval Rules

| Scenario | Approval Required |
|----------|-------------------|
| Reply to known contact | ❌ No (auto-approve) |
| Reply to new contact | ✅ YES |
| Bulk email (>5 recipients) | ✅ YES |
| Email with attachment | ✅ YES |
| Invoice email (template) | ❌ No (auto-approve) |

## File Locations

| Purpose | Location |
|---------|----------|
| Pending emails | `/Needs_Action/EMAIL_*.md` |
| Draft replies | `/Pending_Approval/EMAIL_reply_*.md` |
| Approved sends | `/Approved/EMAIL_*.md` |
| Completed | `/Done/EMAIL_*.md` |

## Example Flow

```
1. Read EMAIL_abc123.md from /Needs_Action/
2. Extract sender: client@example.com
3. Check Company_Handbook.md - is this a known contact?
4. If YES: Draft reply → Move to /Approved/ → Send
5. If NO: Draft reply → Create approval in /Pending_Approval/ → Wait
6. After approval: Send email → Log → Move to /Done/
```

## Important Rules

- **NEVER** send to new contacts without approval
- **ALWAYS** be professional and polite
- **ALWAYS** log sent emails
- Response time target: < 24 hours

---

*Version: 1.0 (Silver Tier)*
