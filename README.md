# AI Employee - Silver Tier

Personal AI FTE (Full-Time Equivalent) System - Silver Tier implementation.

## Features

- **Multiple Watchers**: Gmail, WhatsApp, File System monitoring
- **Agent Skills**: Email, WhatsApp, LinkedIn, Planning, Approval Workflow
- **MCP Servers**: Email sending, LinkedIn posting
- **Human-in-the-Loop**: Approval workflow for sensitive actions
- **Scheduling**: Time-based and recurring task automation
- **Qwen Reasoning**: Comprehensive task processing with skills context

## Setup

```bash
# Install dependencies
uv sync

# Install Playwright browsers
playwright install

# Activate virtual environment
.venv\Scripts\activate  # Windows
```

## Usage

```bash
# Start all watchers (separate terminals)
python src/file_watcher.py --vault ./vault --interval 30
python src/whatsapp_watcher.py --vault ./vault --interval 30
python src/gmail_watcher.py --vault ./vault --interval 120

# Start orchestrator
python src/orchestrator.py --vault ./vault --interval 60

# Check scheduled tasks
python src/scheduler.py --vault ./vault --check

# Authenticate WhatsApp (one-time)
python src/whatsapp_watcher.py --vault ./vault --auth

# Run MCP servers
python mcp/email_server.py
python mcp/linkedin_server.py
```

## Documentation

- [Bronze Tier](docs/bronze/)
  - [What's Included](docs/bronze/whatsintier.md)
  - [Testing Guide](docs/bronze/test.md)
- [Silver Tier](docs/silver/)
  - [What's Included](docs/silver/whatsintier.md)
  - [Testing Guide](docs/silver/test.md)
- [Skills](skills/)
  - [Email Management](skills/email-management.md)
  - [WhatsApp Management](skills/whatsapp-management.md)
  - [LinkedIn Posting](skills/linkedin-posting.md)
  - [Planning & Task Management](skills/planning-task-management.md)
  - [Approval Workflow](skills/approval-workflow.md)

## Project Structure

```
hackathon-0-ai-employee/
├── skills/           # Agent skills documentation
├── src/              # Python source code
│   ├── watchers/     # Watcher implementations
│   └── mcp/          # MCP servers
├── vault/            # Obsidian vault
│   ├── Needs_Action/
│   ├── Plans/
│   ├── Pending_Approval/
│   ├── Approved/
│   └── Done/
├── docs/             # Documentation
└── config/           # Configuration files
```

## License

MIT License - Hackathon Project
