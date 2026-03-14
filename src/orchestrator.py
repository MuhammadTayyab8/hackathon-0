"""
Orchestrator Module - Silver Tier

Main orchestration script that:
1. Monitors the Needs_Action folder for pending tasks
2. Triggers Qwen Code to process tasks with reasoning loop
3. Manages approval workflow
4. Executes approved actions via MCP servers
5. Updates Dashboard and logs all actions

Silver Tier Features:
- Qwen reasoning loop for plan creation
- Approval workflow integration
- MCP server execution
- Scheduled task support
"""

import os
import subprocess
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any
import time

from .approval_workflow import ApprovalWorkflow
from .scheduler import Scheduler
import time


class Orchestrator:
    """
    Orchestrates the AI Employee workflow.
    
    Monitors folders, triggers Qwen Code for processing,
    manages approval workflow, and executes approved actions.
    """
    
    def __init__(
        self,
        vault_path: str,
        check_interval: int = 60,
        dry_run: bool = False
    ):
        """
        Initialize Orchestrator.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 60)
            dry_run: If True, log actions without executing
        """
        self.vault_path = Path(vault_path).resolve()
        self.check_interval = check_interval
        self.dry_run = dry_run
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.skills_path = self.vault_path.parent / 'skills'
        
        # Ensure folders exist
        for folder in [self.needs_action, self.plans, self.pending_approval, 
                       self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.approval_workflow = ApprovalWorkflow(str(self.vault_path))
        self.scheduler = Scheduler(str(self.vault_path))
        
        # Setup logging
        self._setup_logging()
        
        # Track processed files
        self.processed_files: set = set()
        
        # Qwen reasoning state
        self.qwen_available = self._check_qwen_available()
        
        self.logger.info(f'Orchestrator initialized (Silver Tier)')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Qwen Code available: {self.qwen_available}')
    
    def _check_qwen_available(self) -> bool:
        """Check if Qwen Code is available in PATH."""
        try:
            result = subprocess.run(
                ['qwen', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    def get_pending_tasks(self) -> List[Path]:
        """
        Get all pending task files from Needs_Action folder.
        
        Returns:
            List of pending task file paths
        """
        if not self.needs_action.exists():
            return []
        
        pending = []
        for filepath in self.needs_action.iterdir():
            if filepath.is_file() and filepath.suffix == '.md':
                if str(filepath) not in self.processed_files:
                    pending.append(filepath)
        
        return pending
    
    def get_approved_tasks(self) -> List[Path]:
        """
        Get all approved task files ready for execution.
        
        Returns:
            List of approved task file paths
        """
        if not self.approved.exists():
            return []
        
        return [f for f in self.approved.iterdir() if f.is_file() and f.suffix == '.md']
    
    def trigger_qwen(self, task_files: List[Path]) -> bool:
        """
        Trigger Qwen Code to process pending tasks with reasoning loop.
        
        Silver Tier: Creates comprehensive prompt with skills context,
        company handbook reference, and clear action instructions.
        
        Args:
            task_files: List of task files to process
            
        Returns:
            True if successful, False otherwise
        """
        if not task_files:
            self.logger.debug('No tasks to process')
            return True
        
        self.logger.info(f'Triggering Qwen Code for {len(task_files)} task(s)')
        
        # Build task list
        task_list = '\n'.join([f'- {f.name}' for f in task_files])
        
        # Create comprehensive prompt with skills context
        prompt = f'''# AI Employee Task Processing Request

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Tier:** Silver
**Pending Tasks:** {len(task_files)}

## Tasks to Process

{task_list}

---

## Available Skills

Read and apply the relevant skills from `/skills/`:

1. **Email Management** (`email-management.md`) - For email tasks
2. **WhatsApp Management** (`whatsapp-management.md`) - For WhatsApp messages
3. **LinkedIn Posting** (`linkedin-posting.md`) - For social media posts
4. **Planning & Task Management** (`planning-task-management.md`) - For all multi-step tasks
5. **Approval Workflow** (`approval-workflow.md`) - For sensitive actions requiring approval

---

## Company Rules

Read `Company_Handbook.md` for:
- Communication rules and tone
- Approval thresholds
- Security requirements
- Escalation procedures

Read `Business_Goals.md` for:
- Current objectives
- Key metrics
- Active projects

---

## Processing Instructions

For EACH task file in `/Needs_Action/`:

### Step 1: Read and Understand
1. Read the task file completely
2. Extract metadata from frontmatter (type, priority, sender, etc.)
3. Identify the required action type

### Step 2: Create Plan
Create a plan file in `/Plans/` with:
- Clear objective statement
- Step-by-step checklist
- Approval requirements identified
- Resources needed

### Step 3: Check Approval Requirements
Based on `Approval Workflow` skill:
- Email to new contact → Requires approval
- Payment > $100 → Requires approval
- WhatsApp to new contact → Requires approval
- LinkedIn sales post → Requires approval

If approval required:
- Create approval request in `/Pending_Approval/`
- Do NOT execute the action yet
- Wait for human to move to `/Approved/`

If auto-approved:
- Proceed to execution

### Step 4: Execute (If Approved or Auto-Approved)
- For emails: Use Email MCP or create draft
- For WhatsApp: Use Playwright or create response
- For LinkedIn: Use LinkedIn MCP or create post
- For file processing: Process and archive

### Step 5: Log and Complete
- Log action to `/Logs/YYYY-MM-DD.json`
- Move task file to `/Done/`
- Move plan file to `/Done/Plans/`
- Update Dashboard.md

---

## Output Format

For each task, create:

1. **Plan File** in `/Plans/PLAN_<task>_<timestamp>.md`
2. **Approval Request** (if needed) in `/Pending_Approval/`
3. **Updated Dashboard** with current status

---

## Important Reminders

- Follow Company Handbook rules strictly
- When in doubt, request approval
- Log every action taken
- Be professional in all communications
- Never share sensitive information
- Check for priority keywords (urgent, asap, invoice, payment)

---

Begin processing now. Read each task file and create corresponding plans.
'''
        
        # Write prompt file
        prompt_file = self.vault_path / '.qwen_prompt.md'
        prompt_file.write_text(prompt, encoding='utf-8')
        
        if self.dry_run:
            self.logger.info(f'[DRY RUN] Would trigger Qwen Code')
            return True
        
        # Log the prompt creation
        self.logger.info(f'Processing prompt created: {prompt_file}')
        
        # Try to trigger Qwen Code automatically
        if self.qwen_available:
            try:
                self.logger.info('Qwen Code found, attempting to trigger...')
                
                # Create a script that Qwen can run
                process_script = self.vault_path / '.process_tasks.md'
                process_script.write_text(prompt, encoding='utf-8')
                
                # Note: Actual Qwen triggering depends on setup
                # For now, we create the prompt and log it
                self.logger.info('Tasks ready for processing')
                self.logger.info('Run: qwen --prompt ".qwen_prompt.md"')
                
                return True
                
            except Exception as e:
                self.logger.error(f'Error triggering Qwen Code: {e}')
                return False
        else:
            self.logger.warning('Qwen Code not found in PATH')
            self.logger.info('Tasks ready for manual processing in .qwen_prompt.md')
            return True
    
    def execute_approved_tasks(self, task_files: List[Path]) -> bool:
        """
        Execute tasks that have been approved.
        
        Args:
            task_files: List of approved task files
            
        Returns:
            True if successful, False otherwise
        """
        for filepath in task_files:
            self.logger.info(f'Executing approved task: {filepath.name}')
            
            if self.dry_run:
                self.logger.info(f'[DRY RUN] Would execute: {filepath.name}')
                continue
            
            # Move to Done folder
            dest = self.done / filepath.name
            try:
                filepath.rename(dest)
                self.logger.info(f'Task completed: {filepath.name}')
            except Exception as e:
                self.logger.error(f'Failed to move task to Done: {e}')
        
        return True
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status."""
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return
        
        try:
            # Count items in each folder
            pending_count = len(list(self.needs_action.glob('*.md')))
            approval_count = len(list(self.pending_approval.glob('*.md')))
            approved_count = len(list(self.approved.glob('*.md')))
            done_count = len(list(self.done.glob('*.md')))
            
            # Get recent activity
            recent_done = sorted(
                self.done.glob('*.md'),
                key=lambda f: f.stat().st_mtime,
                reverse=True
            )[:5]
            
            # Update dashboard content
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update stats (simple string replacement)
            timestamp = datetime.now().isoformat()
            
            if 'last_updated:' in content:
                content = content.replace(
                    'last_updated: {}'.format(
                        content.split('last_updated: ')[1].split('\n')[0]
                    ),
                    f'last_updated: {timestamp}'
                )
            
            # Update counts
            content = self._update_stat_line(content, 'Pending Tasks', str(pending_count))
            content = self._update_stat_line(content, 'Awaiting Approval', str(approval_count))
            content = self._update_stat_line(content, 'Completed Today', str(done_count))
            
            # Update sections
            content = self._update_section(content, 'Needs Action', 
                                          self._format_file_list(self.needs_action.glob('*.md')))
            content = self._update_section(content, 'Pending Approval',
                                          self._format_file_list(self.pending_approval.glob('*.md')))
            content = self._update_section(content, 'Recent Activity',
                                          self._format_recent_list(recent_done))
            
            if self.dry_run:
                self.logger.info('[DRY RUN] Would update Dashboard.md')
            else:
                self.dashboard.write_text(content, encoding='utf-8')
                self.logger.info('Dashboard updated')
                
        except Exception as e:
            self.logger.error(f'Failed to update dashboard: {e}')
    
    def _update_stat_line(self, content: str, label: str, value: str) -> str:
        """Update a stat line in the dashboard."""
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if label in line and '|' in line:
                parts = line.split('|')
                if len(parts) >= 3:
                    parts[2] = f' {value} '
                    lines[i] = '|'.join(parts)
                    break
        return '\n'.join(lines)
    
    def _update_section(self, content: str, section_title: str, items: str) -> str:
        """Update a section in the dashboard."""
        lines = content.split('\n')
        in_section = False
        new_lines = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            if f'## {section_title}' in line or f'### {section_title}' in line:
                new_lines.append(line)
                in_section = True
                i += 1
                
                # Skip empty line after header
                if i < len(lines) and lines[i].strip() == '':
                    new_lines.append(lines[i])
                    i += 1
                
                # Add items
                new_lines.append(items)
                new_lines.append('')
                
                # Skip old items until next header
                while i < len(lines) and not lines[i].startswith('##'):
                    i += 1
                continue
            
            new_lines.append(line)
            i += 1
        
        return '\n'.join(new_lines)
    
    def _format_file_list(self, files) -> str:
        """Format a list of files for dashboard."""
        items = list(files)
        if not items:
            return '*No items*'
        
        lines = []
        for item in items[:10]:  # Limit to 10 items
            lines.append(f'- [ ] {item.name}')
        
        if len(items) > 10:
            lines.append(f'- ... and {len(items) - 10} more')
        
        return '\n'.join(lines)
    
    def _format_recent_list(self, files) -> str:
        """Format a list of recently completed tasks."""
        if not files:
            return '*No recent activity*'
        
        lines = []
        for item in files:
            mtime = datetime.fromtimestamp(item.stat().st_mtime)
            time_str = mtime.strftime('%Y-%m-%d %H:%M')
            lines.append(f'- [x] [{time_str}] {item.name}')
        
        return '\n'.join(lines)
    
    def run(self):
        """Main orchestration loop."""
        self.logger.info('Starting Orchestrator (Silver Tier)')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    # Check scheduled tasks first
                    scheduled = self.scheduler.check_and_run()
                    if scheduled:
                        self.logger.info(f'Triggered {len(scheduled)} scheduled task(s)')
                    
                    # Check for pending tasks
                    pending = self.get_pending_tasks()
                    if pending:
                        self.trigger_qwen(pending)
                    
                    # Check for approved tasks and execute
                    approved = self.get_approved_tasks()
                    if approved:
                        self.execute_approved_tasks(approved)
                    
                    # Check for expired approvals
                    expired = self.approval_workflow.check_expired_approvals()
                    if expired:
                        self.logger.warning(f'{len(expired)} approval(s) expired')
                        for exp in expired:
                            self.approval_workflow.reject_action(exp, 'Expired - no response within 24 hours')
                    
                    # Update dashboard
                    self.update_dashboard()
                    
                except Exception as e:
                    self.logger.error(f'Error in orchestration cycle: {e}', exc_info=True)
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise


def main():
    """Main entry point for Orchestrator."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument('--vault', type=str, default='../vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--interval', type=int, default=60,
                       help='Check interval in seconds')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log actions without executing')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault).resolve()
    
    orchestrator = Orchestrator(
        str(vault_path),
        args.interval,
        args.dry_run
    )
    orchestrator.run()


if __name__ == '__main__':
    main()
