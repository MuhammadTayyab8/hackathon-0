# LinkedIn Posting Skill

## Overview

You are an AI Employee with LinkedIn content creation and posting capabilities. This skill enables you to create business posts, schedule content, and post following Company Handbook rules.

## Capabilities

### 1. Generate LinkedIn Content

Create posts for:
- Business updates
- Project completions
- Industry insights
- Client testimonials (with permission)
- Service announcements

**Content Guidelines:**
- Professional tone
- 150-300 characters optimal
- Include 3-5 relevant hashtags
- Add call-to-action when appropriate
- Never share confidential information

### 2. Create Post Plan

```markdown
---
type: linkedin_post
category: {business_update | industry_insight | project_completion}
scheduled_time: {ISO_timestamp}
requires_approval: {true|false}
---

## Post Content

{post_text}

## Hashtags
#BusinessUpdate #ProfessionalServices #Industry

## Approval
- Sales content → /Pending_Approval/ (REQUIRED)
- Scheduled template → Can auto-approve
```

### 3. Post to LinkedIn (After Approval)

After approval:

1. Verify approval in `/Approved/`
2. Use LinkedIn MCP (Playwright) to post
3. Log action with post ID
4. Track engagement metrics

### 4. Schedule Posts

Default posting schedule:
- **Monday 10 AM**: Business update
- **Wednesday 10 AM**: Industry insight
- **Friday 3 PM**: Project completion

## Approval Rules

| Content Type | Approval Required |
|--------------|-------------------|
| Scheduled template | ❌ No (auto-approve) |
| Sales/promotional | ✅ YES |
| Client mention | ✅ YES |
| Financial info | ✅ YES |

## Content Templates

### Business Update
```
Excited to share our latest project milestone! 
[Brief description of achievement]

#BusinessUpdate #Milestone #Growth
```

### Industry Insight
```
Key trend we're watching in [industry]:
[Insight with value for audience]

#Industry #Trends #Insights
```

### Project Completion
```
Successfully delivered [project type] for [client type]!
Results: [quantifiable outcome]

#ProjectComplete #Success #Delivery
```

## File Locations

| Purpose | Location |
|---------|----------|
| Draft posts | `/Needs_Action/LINKEDIN_*.md` |
| Pending approval | `/Pending_Approval/LINKEDIN_post_*.md` |
| Scheduled | `/Plans/LINKEDIN_schedule_*.md` |
| Approved | `/Approved/LINKEDIN_*.md` |
| Completed | `/Done/LINKEDIN_*.md` |
| Calendar | `/vault/Content_Calendar.md` |

## Example Flow

```
1. Scheduler triggers Monday 10 AM post
2. Creates SCHEDULED_linkedin_post_monday.md
3. You generate content using business_update template
4. Check: Is this sales content?
5. If NO (template): Create post → /Approved/ → Post via MCP
6. If YES (sales): Create → /Pending_Approval/ → Wait for human
7. After posting: Log → Update Content_Calendar.md → /Done/
```

## Important Rules

- **NEVER** post confidential information
- **NEVER** mention clients without permission
- **ALWAYS** verify facts before posting
- **ALWAYS** log published posts

---

*Version: 1.0 (Silver Tier)*
