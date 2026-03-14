# LinkedIn Posting Skill

## Overview

This skill enables the AI Employee to create and post business content on LinkedIn automatically. Posts are designed to generate sales and build professional presence.

## Capabilities

### 1. Generate LinkedIn Content

**When to use:** Scheduled posting or on-demand content creation

**Content Types:**
- Business updates
- Project completions
- Industry insights
- Client testimonials (with permission)
- Educational content
- Service announcements

**Content Guidelines:**
- Professional tone
- 150-300 characters for optimal engagement
- Include relevant hashtags (3-5)
- Add call-to-action when appropriate
- Never share confidential information

**Template:**
```markdown
---
type: linkedin_post
category: business_update
scheduled_time: {ISO_timestamp}
requires_approval: true
---

## Post Content

{post_text}

## Hashtags
#BusinessUpdate #ProfessionalServices #Industry

## Media (optional)
- Image: /vault/Media/post_image.png
- Document: /vault/Media/case_study.pdf

## Approval Status
- [ ] Ready for approval
- [ ] Approved (ready to post)
```

### 2. Schedule Posts

**When to use:** For consistent posting schedule

**Recommended Schedule:**
- Monday: Business update/weekly goals
- Wednesday: Industry insight/tip
- Friday: Project completion/client win

**Timing:**
- Best engagement: 9-11 AM, 12-1 PM
- Avoid: Weekends, holidays, after 6 PM

### 3. Post to LinkedIn (via MCP/Playwright)

**When to use:** After approval granted

**Process:**
1. Verify approval in `/Approved/LINKEDIN_*.md`
2. Launch LinkedIn via Playwright
3. Navigate to post creation
4. Enter content and hashtags
5. Attach media if included
6. Publish post
7. Log action
8. Move to `/Done/`

**Playwright Script:**
```python
from playwright.sync_api import sync_playwright
from datetime import datetime

def post_to_linkedin(content: str, hashtags: list, media_path: str = None):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        # Navigate to LinkedIn
        page.goto('https://www.linkedin.com/feed/')
        
        # Wait for feed to load
        page.wait_for_selector('[data-id="gh-feed"]', timeout=30000)
        
        # Click on post creation box
        page.click('[data-testid="update-editor-start"]')
        
        # Wait for editor and enter content
        page.wait_for_selector('[aria-label="What do you want to talk about?"]')
        page.fill('[aria-label="What do you want to talk about?"]', 
                  content + ' ' + ' '.join(hashtags))
        
        # Add media if provided
        if media_path:
            page.set_input_files('input[type="file"]', media_path)
        
        # Post
        page.click('button:has-text("Post")')
        
        # Wait for confirmation
        page.wait_for_selector('.post-creation-success', timeout=10000)
        
        browser.close()
```

### 4. Generate Sales Content

**When to use:** Weekly sales-focused posts

**Content Framework:**

```markdown
## Problem-Agitate-Solve (PAS)

**Problem:** Identify common client pain point
**Agitate:** Explain consequences of not solving
**Solve:** Present your service as solution
**CTA:** Clear call-to-action

Example:
"Struggling with manual data entry? (Problem)
Hours wasted on repetitive tasks add up. (Agitate)
Our automation solutions can reduce this by 80%. (Solve)
DM us for a free consultation. (CTA)"
```

### 5. Engagement Tracking

**When to use:** After posts are published

**Metrics to Track:**
- Likes/reactions
- Comments
- Shares
- Click-through rate
- New connections

**Log Format:**
```json
{
  "post_id": "linkedin_20260107_001",
  "posted_at": "2026-01-07T10:00:00Z",
  "content_preview": "Business update...",
  "metrics": {
    "likes": 0,
    "comments": 0,
    "shares": 0
  },
  "status": "published"
}
```

## Approval Workflow

### Auto-Approve Conditions
- Scheduled posts from pre-approved templates
- Reposts of company content
- Standard business updates

### Requires Human Approval
- First-time content type
- Sales/promotional posts
- Posts mentioning specific clients
- Posts with financial information
- Response to comments/controversy

## Content Calendar

Maintain in `/vault/Content_Calendar.md`:

```markdown
# LinkedIn Content Calendar

## Week 1 (Jan 1-7)
- [ ] Monday: New Year business goals
- [ ] Wednesday: Industry trend insight
- [ ] Friday: Project completion highlight

## Week 2 (Jan 8-14)
- [ ] Monday: Client testimonial
- [ ] Wednesday: Service spotlight
- [ ] Friday: Team/behind-the-scenes
```

## File Locations

| Purpose | Location |
|---------|----------|
| Draft posts | `/Needs_Action/LINKEDIN_*.md` |
| Pending approval | `/Pending_Approval/LINKEDIN_post_*.md` |
| Approved posts | `/Approved/LINKEDIN_*.md` |
| Scheduled posts | `/Plans/LINKEDIN_schedule_*.md` |
| Completed | `/Done/LINKEDIN_*.md` |
| Content calendar | `/vault/Content_Calendar.md` |
| Media files | `/vault/Media/` |

## Error Handling

### Common Issues

1. **LinkedIn Session Expired**
   - Log error
   - Create alert for re-authentication
   - Queue post for later

2. **Post Failed**
   - Retry once after 60 seconds
   - If fails, save draft and alert
   - Log error details

3. **Content Too Long**
   - Auto-truncate to 3000 characters
   - Flag for review
   - Suggest edits

## Security Rules

1. Never post confidential business information
2. Client mentions require written permission
3. Financial claims must be verifiable
4. Respect LinkedIn Terms of Service
5. No automated connection requests

## Integration Points

- **Orchestrator**: Triggers scheduled posts
- **Playwright Skill**: Browser automation
- **Dashboard**: Shows posting stats
- **Content Calendar**: Tracks schedule

## Example Flow

```
1. Orchestrator → Detects scheduled post time
2. Orchestrator → Creates LINKEDIN_post_20260107.md
3. Qwen Code → Generates content from template
4. Qwen Code → Creates approval file in /Pending_Approval/
5. Human → Reviews and moves to /Approved/
6. Orchestrator → Triggers LinkedIn MCP
7. LinkedIn MCP → Posts via Playwright
8. Qwen Code → Logs post, updates Dashboard
```

---

*Version: 1.0 | Silver Tier*
