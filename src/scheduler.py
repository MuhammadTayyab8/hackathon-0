"""
Scheduling Module

Provides scheduling capabilities for recurring tasks and time-based actions.
Supports cron-like scheduling and Windows Task Scheduler integration.

Silver Tier Features:
- Daily briefing generation
- Scheduled LinkedIn posts
- Periodic task reminders
- Weekly audit triggers
"""

import json
import subprocess
import platform
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Callable


class Scheduler:
    """
    Task scheduler for AI Employee.
    
    Supports:
    - Interval-based scheduling (every X seconds/minutes/hours)
    - Time-based scheduling (at specific times)
    - Cron-like expressions (basic support)
    - System task scheduler integration
    """
    
    def __init__(self, vault_path: str, config_path: str = None):
        """
        Initialize Scheduler.
        
        Args:
            vault_path: Path to Obsidian vault
            config_path: Path to schedule configuration file
        """
        self.vault_path = Path(vault_path)
        self.config_path = Path(config_path) if config_path else self.vault_path / 'config' / 'schedules.json'
        self.logs = self.vault_path / 'Logs'
        self.plans = self.vault_path / 'Plans'
        
        # Ensure directories exist
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        self.plans.mkdir(parents=True, exist_ok=True)
        
        # Load schedules
        self.schedules = self._load_schedules()
    
    def _load_schedules(self) -> Dict[str, Any]:
        """Load schedules from config file."""
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding='utf-8'))
            except Exception:
                pass
        
        # Default schedules
        return {
            'schedules': [
                {
                    'id': 'daily_briefing',
                    'name': 'Daily CEO Briefing',
                    'type': 'time',
                    'time': '08:00',  # 8 AM daily
                    'action': 'generate_briefing',
                    'enabled': True,
                    'last_run': None
                },
                {
                    'id': 'weekly_audit',
                    'name': 'Weekly Business Audit',
                    'type': 'weekday',
                    'weekday': 0,  # Monday
                    'time': '07:00',
                    'action': 'weekly_audit',
                    'enabled': True,
                    'last_run': None
                },
                {
                    'id': 'linkedin_post_monday',
                    'name': 'Monday LinkedIn Post',
                    'type': 'weekday',
                    'weekday': 0,  # Monday
                    'time': '10:00',
                    'action': 'linkedin_post',
                    'template': 'business_update',
                    'enabled': True,
                    'last_run': None
                },
                {
                    'id': 'linkedin_post_wednesday',
                    'name': 'Wednesday LinkedIn Post',
                    'type': 'weekday',
                    'weekday': 2,  # Wednesday
                    'time': '10:00',
                    'action': 'linkedin_post',
                    'template': 'industry_insight',
                    'enabled': True,
                    'last_run': None
                },
                {
                    'id': 'linkedin_post_friday',
                    'name': 'Friday LinkedIn Post',
                    'type': 'weekday',
                    'weekday': 4,  # Friday
                    'time': '15:00',
                    'action': 'linkedin_post',
                    'template': 'project_completion',
                    'enabled': True,
                    'last_run': None
                }
            ]
        }
    
    def save_schedules(self):
        """Save schedules to config file."""
        self.config_path.write_text(json.dumps(self.schedules, indent=2), encoding='utf-8')
    
    def add_schedule(
        self,
        id: str,
        name: str,
        schedule_type: str,
        action: str,
        **kwargs
    ):
        """
        Add a new schedule.
        
        Args:
            id: Unique schedule ID
            name: Human-readable name
            schedule_type: 'interval', 'time', 'weekday', 'cron'
            action: Action to trigger
            **kwargs: Type-specific parameters
        """
        schedule = {
            'id': id,
            'name': name,
            'type': schedule_type,
            'action': action,
            'enabled': True,
            'last_run': None,
            **kwargs
        }
        
        self.schedules['schedules'].append(schedule)
        self.save_schedules()
    
    def check_and_run(self) -> List[Dict[str, Any]]:
        """
        Check all schedules and run due tasks.
        
        Returns:
            List of triggered actions
        """
        triggered = []
        now = datetime.now()
        
        for schedule in self.schedules['schedules']:
            if not schedule.get('enabled', True):
                continue
            
            if self._is_due(schedule, now):
                action = self._create_action_file(schedule)
                triggered.append({
                    'schedule_id': schedule['id'],
                    'action': schedule['action'],
                    'action_file': str(action)
                })
                
                # Update last run
                schedule['last_run'] = now.isoformat()
        
        if triggered:
            self.save_schedules()
        
        return triggered
    
    def _is_due(self, schedule: Dict[str, Any], now: datetime) -> bool:
        """Check if a schedule is due."""
        schedule_type = schedule.get('type')
        
        if schedule_type == 'interval':
            last_run = schedule.get('last_run')
            if not last_run:
                return True
            
            interval_seconds = schedule.get('interval_seconds', 3600)
            last_run_dt = datetime.fromisoformat(last_run)
            return (now - last_run_dt).total_seconds() >= interval_seconds
        
        elif schedule_type == 'time':
            time_str = schedule.get('time', '00:00')
            hour, minute = map(int, time_str.split(':'))
            
            # Check if already run today
            last_run = schedule.get('last_run')
            if last_run:
                last_run_dt = datetime.fromisoformat(last_run)
                if last_run_dt.date() == now.date():
                    return False
            
            return now.hour == hour and now.minute == minute
        
        elif schedule_type == 'weekday':
            time_str = schedule.get('time', '00:00')
            hour, minute = map(int, time_str.split(':'))
            weekday = schedule.get('weekday', 0)
            
            # Check if already run this week
            last_run = schedule.get('last_run')
            if last_run:
                last_run_dt = datetime.fromisoformat(last_run)
                if last_run_dt.isocalendar()[1] == now.isocalendar()[1]:  # Same week
                    return False
            
            return now.weekday() == weekday and now.hour == hour and now.minute == minute
        
        elif schedule_type == 'cron':
            # Basic cron support: minute hour day month weekday
            cron_expr = schedule.get('cron', '* * * * *')
            parts = cron_expr.split()
            
            if len(parts) >= 2:
                minute, hour = parts[0], parts[1]
                if minute != '*' and int(minute) != now.minute:
                    return False
                if hour != '*' and int(hour) != now.hour:
                    return False
            
            return True
        
        return False
    
    def _create_action_file(self, schedule: Dict[str, Any]) -> Path:
        """Create an action file for a scheduled task."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"SCHEDULED_{schedule['id']}_{timestamp}.md"
        filepath = self.plans / filename
        
        content = f'''---
type: scheduled_task
schedule_id: {schedule['id']}
schedule_name: {schedule['name']}
action: {schedule['action']}
triggered_at: {datetime.now().isoformat()}
status: pending
---

# Scheduled Task: {schedule['name']}

## Schedule Details

- **Schedule ID:** {schedule['id']}
- **Action:** {schedule['action']}
- **Triggered:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Type:** {schedule.get('type', 'unknown')}

## Task Description

This task was automatically triggered by the scheduler.

## Action Required

'''
        
        # Add action-specific content
        action = schedule['action']
        
        if action == 'generate_briefing':
            content += '''
1. Read Business_Goals.md for objectives
2. Check /Done/ folder for completed tasks this week
3. Review /Logs/ for transaction summary
4. Generate CEO Briefing in /Briefings/
5. Update Dashboard.md
'''
        elif action == 'weekly_audit':
            content += '''
1. Review all transactions from past week
2. Categorize uncategorized transactions
3. Check for subscription renewals
4. Identify cost optimization opportunities
5. Generate audit report in /Briefings/
'''
        elif action == 'linkedin_post':
            template = schedule.get('template', 'business_update')
            content += f'''
1. Generate LinkedIn post using template: {template}
2. Add relevant hashtags
3. Create approval request in /Pending_Approval/
4. Post after approval

## Template: {template}

See skills/linkedin-posting.md for template details.
'''
        
        content += '''
## Completion

- [ ] Task completed
- [ ] Logged action
- [ ] Updated Dashboard

---
*Generated by AI Employee Scheduler*
'''
        
        filepath.write_text(content, encoding='utf-8')
        return filepath
    
    def setup_system_scheduler(self):
        """
        Set up system-level scheduler (cron or Task Scheduler).
        
        Creates a system task that runs the orchestrator periodically.
        """
        system = platform.system()
        
        if system == 'Windows':
            return self._setup_windows_task_scheduler()
        else:
            return self._setup_cron()
    
    def _setup_windows_task_scheduler(self) -> Dict[str, Any]:
        """Set up Windows Task Scheduler."""
        script_path = Path(__file__).parent / 'orchestrator.py'
        vault_path = self.vault_path
        
        # Create task XML
        task_name = 'AI_Employee_Orchestrator'
        
        # Command to run
        command = f'python "{script_path}" --vault "{vault_path}" --interval 60'
        
        result = {
            'system': 'Windows',
            'task_name': task_name,
            'command': command,
            'instructions': f'''
To create the scheduled task, run this command in PowerShell (as Administrator):

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "{script_path} --vault {vault_path} --interval 60"
$trigger = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId "{subprocess.check_output('whoami').decode().strip()}" -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "{task_name}" -Action $action -Trigger $trigger -Principal $principal
```

To run every hour instead of at startup:
```powershell
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
```

To view task:
```powershell
Get-ScheduledTask -TaskName "{task_name}"
```

To remove task:
```powershell
Unregister-ScheduledTask -TaskName "{task_name}" -Confirm:$false
```
'''
        }
        
        return result
    
    def _setup_cron(self) -> Dict[str, Any]:
        """Set up cron job for Unix-like systems."""
        script_path = Path(__file__).parent / 'orchestrator.py'
        vault_path = self.vault_path
        
        cron_entry = f'*/5 * * * * python {script_path} --vault {vault_path} --interval 60 >> {self.logs}/cron.log 2>&1'
        
        result = {
            'system': 'Unix/Linux/macOS',
            'cron_entry': cron_entry,
            'instructions': f'''
To set up the cron job, run:

```bash
crontab -e
```

Add this line:
```
{cron_entry}
```

To view current cron jobs:
```bash
crontab -l
```

To remove:
```bash
crontab -r
```
'''
        }
        
        return result


def main():
    """Test scheduler."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Scheduler')
    parser.add_argument('--vault', type=str, default='../vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--check', action='store_true',
                       help='Check and run due schedules')
    parser.add_argument('--setup-system', action='store_true',
                       help='Set up system scheduler')
    
    args = parser.parse_args()
    vault_path = Path(args.vault).resolve()
    
    scheduler = Scheduler(str(vault_path))
    
    if args.setup_system:
        result = scheduler.setup_system_scheduler()
        print(f"System Scheduler Setup ({result['system']})")
        print("=" * 50)
        print(result['instructions'])
    elif args.check:
        triggered = scheduler.check_and_run()
        if triggered:
            print(f'Triggered {len(triggered)} task(s):')
            for task in triggered:
                print(f"  - {task['schedule_id']}: {task['action']}")
        else:
            print('No tasks due at this time.')
    else:
        print('AI Employee Scheduler')
        print(f'Vault: {vault_path}')
        print(f'Schedules: {len(scheduler.schedules["schedules"])}')
        print('\nUse --check to run due tasks')
        print('Use --setup-system to configure system scheduler')


if __name__ == '__main__':
    main()
