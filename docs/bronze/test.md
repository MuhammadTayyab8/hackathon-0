# Bronze Tier - Testing Guide

## Prerequisites

Before testing, ensure you have:

- [ ] Python 3.13 or higher installed
- [ ] Obsidian installed (optional, for viewing vault)
- [ ] Qwen Code installed and accessible from command line
- [ ] All files from the Bronze tier implemented

---

## Setup Steps

### Step 1: Verify Project Structure

Open a terminal and navigate to the project directory:

```bash
cd D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee
```

Verify the structure exists:

```
hackathon-0-ai-employee/
├── src/
│   ├── __init__.py
│   ├── base_watcher.py
│   ├── file_watcher.py
│   ├── gmail_watcher.py
│   └── orchestrator.py
    └── process_tasks.py
├── vault/
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── Business_Goals.md
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Done/
│   └── Logs/
├── requirements.txt
├── pyproject.toml
└── docs/bronze/
    ├── whatsintier.md
    └── test.md
```

### Step 2: Set Up Python Environment (Optional)

If you want to use UV for dependency management:

```bash
# Install UV if not already installed
pip install uv

# Create virtual environment and install
uv venv
uv pip install -e .
```

For Bronze tier, no external dependencies are required for the file watcher.

---

## Execution Steps

### Test 1: File Watcher (End-to-End)

This test verifies that dropping a file triggers the watcher and creates an action file.

#### 1. Start the File Watcher

Open a terminal in the `src` directory:

```bash
cd D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\src
python file_watcher.py --vault ../vault --interval 5
```

**Expected Output:**
```
2026-01-07 10:00:00 - FileDropWatcher - INFO - Starting FileDropWatcher
2026-01-07 10:00:00 - FileDropWatcher - INFO - Vault path: D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault
2026-01-07 10:00:00 - FileDropWatcher - INFO - Check interval: 5s
2026-01-07 10:00:00 - FileDropWatcher - INFO - Watching folder: D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Inbox
```

**Leave this terminal running.**

#### 2. Drop a Test File

Open another terminal or File Explorer. Create a test file in the Inbox:

```bash
# Create a test text file
echo "This is a test file for processing" > "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Inbox\test_document.txt"
```

Or simply copy any file (image, PDF, document) to the `/vault/Inbox/` folder.

#### 3. Verify Action File Created

Watch the first terminal for output:

**Expected Output:**
```
2026-01-07 10:00:05 - FileDropWatcher - INFO - New file detected: test_document.txt
2026-01-07 10:00:05 - FileDropWatcher - INFO - Created action file: FILE_test_document_txt_2026-01-07_10-00-05.md
```

#### 4. Check the Action File

Navigate to `/vault/Needs_Action/` and open the created `.md` file:

**Expected Content:**
```markdown
---
type: file_drop
original_name: test_document.txt
file_type: .txt
size: 37
priority: normal
created: 2026-01-07T10:00:05
status: pending
---

## File Details

- **Original Name:** test_document.txt
- **File Type:** .txt
- **Size:** 37.00 B
- **Detected:** 2026-01-07 10:00:05

## Description

A new file was dropped in the inbox for processing.

...
```

**✅ Test Passed** if action file is created with correct metadata.

#### 5. Stop the Watcher

Press `Ctrl+C` in the watcher terminal to stop.

---

### Test 2: Orchestrator

This test verifies that the orchestrator detects pending tasks and creates processing prompts.

#### 1. Ensure Pending Task Exists

From Test 1, you should have a file in `/vault/Needs_Action/`. If not, repeat Test 1.

#### 2. Start the Orchestrator

Open a new terminal:

```bash
cd D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\src
python orchestrator.py --vault ../vault --interval 10
```

**Expected Output:**
```
2026-01-07 10:05:00 - Orchestrator - INFO - Orchestrator initialized
2026-01-07 10:05:00 - Orchestrator - INFO - Vault path: D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault
2026-01-07 10:05:00 - Orchestrator - INFO - Starting Orchestrator
2026-01-07 10:05:00 - Orchestrator - INFO - Check interval: 10s
2026-01-07 10:05:00 - Orchestrator - INFO - Triggering Qwen Code for 1 task(s)
2026-01-07 10:05:00 - Orchestrator - INFO - Processing prompt created: .qwen_prompt.md
```

#### 3. Verify Processing Prompt

Check that `.qwen_prompt.md` was created in the vault:

```bash
cat ../vault/.qwen_prompt.md
```

**Expected Content:**
```markdown
## Task Processing Request

Please process the following pending tasks in the Obsidian vault:

- FILE_test_document_txt_2026-01-07_10-00-05.md

**Instructions:**

1. Read each task file in /Needs_Action/
2. Read the Company_Handbook.md for rules and guidelines
...
```

#### 4. Verify Dashboard Update

Open `Dashboard.md` and check if it was updated:

**Expected Changes:**
- `last_updated` timestamp changed
- "Pending Tasks" count updated
- "Needs Action" section lists the file

**✅ Test Passed** if prompt is created and dashboard is updated.

#### 5. Stop the Orchestrator

Press `Ctrl+C` to stop.

---

### Test 3: Manual Qwen Code Processing

This test simulates Qwen Code processing a task.

#### 1. Read the Prompt

Open `.qwen_prompt.md` to see what Qwen would process.

#### 2. Manually Process the Task

Open the task file in `/vault/Needs_Action/` and read it.

#### 3. Create a Plan

Create a new file in `/vault/Plans/`:

```markdown
---
created: 2026-01-07T10:10:00
status: completed
---

## Objective
Process the dropped test file

## Steps
- [x] Read file: test_document.txt
- [x] Determine action: Review and archive
- [x] Move file to archive
- [x] Update Dashboard

## Notes
Test file processed successfully.
```

#### 4. Move Task to Done

Move the action file from `/Needs_Action/` to `/vault/Done/`:

```bash
mv "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Needs_Action\FILE_test_document_txt_*.md" "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Done\"
```

#### 5. Update Dashboard

Manually update `Dashboard.md` to reflect the completed task:

```markdown
## ✅ Recent Activity

- [x] [2026-01-07 10:10] FILE_test_document_txt_2026-01-07_10-00-05.md
```

**✅ Test Passed** if task is moved and dashboard updated.

---

## Expected Results Summary

| Test | Expected Outcome |
|------|------------------|
| File Watcher | Action file created in `/Needs_Action/` |
| Orchestrator | Processing prompt created, Dashboard updated |
| Manual Processing | Plan created, task moved to `/Done/` |

---

## Troubleshooting

### Issue: Watcher doesn't detect files

**Solution:**
- Ensure the watcher is running before dropping the file
- Check that the file is not hidden (starts with `.`)
- Verify the `/vault/Inbox/` folder exists

### Issue: Action file not created

**Solution:**
- Check watcher logs for errors
- Ensure write permissions on `/vault/Needs_Action/`
- Try running with `--dry-run` to see what would happen

### Issue: Orchestrator doesn't trigger

**Solution:**
- Verify files exist in `/Needs_Action/`
- Check orchestrator logs for errors
- Ensure `.md` extension on action files

### Issue: Dashboard not updating

**Solution:**
- Check that `Dashboard.md` exists
- Verify write permissions
- Check orchestrator logs for update errors

---

## Clean Up

After testing, clean up test files:

```bash
# Remove test action files
rm "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Needs_Action\FILE_test_*.md"
rm "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Done\FILE_test_*.md"
rm "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\.qwen_prompt.md"

# Remove test file from inbox
rm "D:\Tayyab\AI-Hackathon\hackathon-0-ai-employee\vault\Inbox\test_document.txt"
```

---

## Success Criteria

Bronze Tier is **complete and working** when:

- [x] File dropped in `/vault/Inbox/` creates action file in `/vault/Needs_Action/`
- [x] Orchestrator detects pending tasks
- [x] Processing prompt is created for Qwen Code
- [x] Dashboard.md is updated with current status
- [x] All actions are logged in `/vault/Logs/`
- [x] Tasks can be manually processed and moved to `/Done/`

---

*Congratulations! You have a working Bronze Tier AI Employee foundation.*
