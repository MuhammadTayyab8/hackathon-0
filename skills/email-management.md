# Email Management Skill

## Overview

This skill enables the AI Employee to manage email communications including reading, composing, sending, and organizing emails. All email actions follow the Company Handbook rules and require human approval for sensitive operations.

## Capabilities

### 1. Read Emails

**When to use:** When processing email action files from `/Needs_Action/`

**How to use:**
1. Locate email action file in `/Needs_Action/EMAIL_*.md`
2. Extract sender, subject, and content from frontmatter
3. Read full content from the action file
4. Check priority level (high/normal)
5. Determine appropriate response action

**Example:**
```markdown
# From action file
type: email
sender: client@example.com
subject: Invoice Request
priority: high
```

### 2. Compose Email Reply

**When to use:** When a response is needed to an email

**Rules:**
- Always be professional and polite
- Response time target: < 24 hours
- **REQUIRES APPROVAL** for new contacts
- **REQUIRES APPROVAL** for bulk sends (>5 recipients)

**Template:**
```markdown
---
type: email_reply
to: {recipient_email}
subject: Re: {original_subject}
requires_approval: true
---

## Draft Content

{email_body}

## Approval Status
- [ ] Ready for approval (move to /Pending_Approval/)
- [ ] Approved (move to /Approved/)
```

### 3. Send Email (via MCP)

**When to use:** After approval is granted

**Process:**
1. Ensure approval file exists in `/Approved/`
2. Call Email MCP server with parameters
3. Log the action to `/Logs/YYYY-MM-DD.json`
4. Move task to `/Done/`

**MCP Call Format:**
```json
{
  "to": "recipient@example.com",
  "subject": "Email Subject",
  "body": "Email content",
  "attachments": []
}
```

### 4. Forward Email

**When to use:** When email needs to be sent to another party

**Rules:**
- **ALWAYS requires approval** for forwarding
- Include original context
- Add forwarding note

### 5. Archive Processed Emails

**When to use:** After email is processed

**Process:**
1. Mark email as read (if using Gmail API)
2. Move action file to `/Done/`
3. Update Dashboard.md
4. Log action

## Approval Workflow

### Auto-Approve Conditions
- Reply to known contacts (in Company_Handbook approved list)
- Standard invoice responses
- Acknowledgment emails

### Requires Human Approval
- New contacts (first-time senders)
- Bulk emails (>5 recipients)
- Emails with attachments
- Financial information in response
- Sensitive business information

## File Locations

| Purpose | Location |
|---------|----------|
| Pending emails | `/Needs_Action/EMAIL_*.md` |
| Draft replies | `/Pending_Approval/EMAIL_reply_*.md` |
| Approved sends | `/Approved/EMAIL_*.md` |
| Completed | `/Done/EMAIL_*.md` |
| Logs | `/Logs/YYYY-MM-DD.json` |

## Error Handling

### Common Issues

1. **Invalid Email Address**
   - Log error
   - Move to `/Rejected/` with reason
   - Notify user

2. **MCP Server Unavailable**
   - Queue for retry
   - Log error
   - Continue with other tasks

3. **Approval Timeout**
   - Flag for human review
   - Send reminder if >24 hours

## Integration Points

- **File Watcher**: Creates email action files
- **Orchestrator**: Triggers email processing
- **Email MCP**: Sends actual emails
- **Dashboard**: Shows email stats

## Example Flow

```
1. Gmail Watcher → Creates EMAIL_abc123.md in /Needs_Action/
2. Qwen Code → Reads file, composes reply
3. Qwen Code → Creates EMAIL_reply_abc123.md in /Pending_Approval/
4. Human → Moves file to /Approved/
5. Orchestrator → Triggers Email MCP
6. Email MCP → Sends email
7. Qwen Code → Moves to /Done/, updates Dashboard
```

## Security Rules

1. Never log email passwords or tokens
2. Never auto-send to new contacts
3. Always log sent emails
4. Respect unsubscribe requests
5. Flag suspicious sender patterns

---

*Version: 1.0 | Silver Tier*
