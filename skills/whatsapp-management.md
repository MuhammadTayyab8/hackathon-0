# WhatsApp Management Skill

## Overview

This skill enables the AI Employee to monitor and respond to WhatsApp messages. Uses Playwright for WhatsApp Web automation. All responses follow Company Handbook rules.

## Capabilities

### 1. Monitor WhatsApp Messages

**When to use:** Continuous monitoring via WhatsApp Watcher

**Keywords to Flag:**
- `urgent`
- `asap`
- `invoice`
- `payment`
- `help`
- `pricing`
- `quote`

**Process:**
1. WhatsApp Watcher runs every 30 seconds
2. Scans for unread messages with keywords
3. Creates action file in `/Needs_Action/WHATSAPP_*.md`
4. Marks message as high priority if keyword detected

### 2. Compose WhatsApp Response

**When to use:** When a response is needed

**Rules:**
- Maintain professional tone
- Response time target: < 1 hour for urgent, < 24 hours for normal
- Keep messages concise
- **REQUIRES APPROVAL** for new contacts

**Template:**
```markdown
---
type: whatsapp_reply
to: {contact_name_or_number}
original_message: {message_id}
requires_approval: true
---

## Draft Response

{response_text}

## Approval Status
- [ ] Ready for approval
- [ ] Approved (ready to send)
```

### 3. Send WhatsApp Message (via MCP/Playwright)

**When to use:** After approval granted

**Process:**
1. Verify approval file in `/Approved/`
2. Launch WhatsApp Web via Playwright
3. Navigate to contact chat
4. Type and send message
5. Log action
6. Move to `/Done/`

**Playwright Script:**
```python
from playwright.sync_api import sync_playwright

def send_whatsapp_message(contact: str, message: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto('https://web.whatsapp.com')
        
        # Wait for QR code scan (session should be saved)
        page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
        
        # Search for contact
        page.fill('[data-testid="search"]', contact)
        page.click(f'[aria-label="{contact}"]')
        
        # Type and send message
        page.fill('[data-testid="compose-input"]', message)
        page.keyboard.press('Enter')
        
        browser.close()
```

### 4. Broadcast Messages

**When to use:** For business announcements

**Rules:**
- **ALWAYS requires human approval**
- Max 50 recipients per batch
- Include opt-out information
- Respect quiet hours (9 PM - 8 AM)

## Approval Workflow

### Auto-Approve Conditions
- Reply to known clients
- Standard responses (invoice sent, meeting confirmed)
- Acknowledgment messages

### Requires Human Approval
- New contacts
- Pricing information
- Payment details
- Broadcast messages
- Meeting rescheduling

## File Locations

| Purpose | Location |
|---------|----------|
| Pending messages | `/Needs_Action/WHATSAPP_*.md` |
| Draft replies | `/Pending_Approval/WHATSAPP_reply_*.md` |
| Approved sends | `/Approved/WHATSAPP_*.md` |
| Completed | `/Done/WHATSAPP_*.md` |
| Session data | `~/.whatsapp_session/` (secured) |

## Contact Management

### Known Contacts List

Maintain in `Company_Handbook.md`:

```markdown
## Approved WhatsApp Contacts
- Client A: +1234567890
- Client B: +0987654321
- Vendor X: +1122334455
```

### New Contact Handling

1. Detect first message from unknown number
2. Create contact info file in `/Inbox/NEW_CONTACT_*.md`
3. Flag for human review
4. Add to approved list after verification

## Error Handling

### Common Issues

1. **WhatsApp Web Session Expired**
   - Log error
   - Create alert file for QR scan
   - Pause WhatsApp operations

2. **Contact Not Found**
   - Verify number format
   - Flag for human review
   - Move to `/Rejected/`

3. **Message Send Failed**
   - Retry once after 30 seconds
   - If fails again, flag for manual send
   - Log error details

## Security Rules

1. Never store phone numbers in plain text logs
2. Session data encrypted
3. No auto-reply to unknown numbers
4. Respect Do-Not-Disturb requests
5. Log all sent messages

## Integration Points

- **WhatsApp Watcher**: Detects new messages
- **Orchestrator**: Triggers response processing
- **Playwright Skill**: Browser automation
- **Dashboard**: Shows message stats

## Example Flow

```
1. WhatsApp Watcher → Detects "invoice" keyword
2. WhatsApp Watcher → Creates WHATSAPP_client_a.md in /Needs_Action/
3. Qwen Code → Reads file, composes response
4. Qwen Code → Creates WHATSAPP_reply_client_a.md in /Pending_Approval/
5. Human → Reviews and moves to /Approved/
6. Orchestrator → Triggers WhatsApp MCP
7. WhatsApp MCP → Sends message via Playwright
8. Qwen Code → Moves to /Done/, updates Dashboard
```

---

*Version: 1.0 | Silver Tier*
