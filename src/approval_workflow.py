"""
Approval Workflow Module

Implements Human-in-the-Loop (HITL) approval system.
Manages approval requests, processes approved actions, and handles rejections.
"""

import json
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List


class ApprovalWorkflow:
    """
    Manages the approval workflow for sensitive actions.
    """
    
    # Approval thresholds from Company Handbook
    APPROVAL_RULES = {
        'email': {
            'auto_approve': ['known_contact', 'template_invoice'],
            'require_approval': ['new_contact', 'bulk_send', 'has_attachment']
        },
        'payment': {
            'auto_approve': ['recurring_under_50'],
            'require_approval': ['new_payee', 'over_100', 'one_time_over_50']
        },
        'whatsapp': {
            'auto_approve': ['known_contact'],
            'require_approval': ['new_contact']
        },
        'linkedin': {
            'auto_approve': ['scheduled_template'],
            'require_approval': ['sales_content', 'client_mention']
        }
    }
    
    def __init__(self, vault_path: str):
        """
        Initialize Approval Workflow.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.pending_approval, self.approved, self.rejected, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
    
    def requires_approval(self, action_type: str, context: Dict[str, Any]) -> bool:
        """
        Determine if an action requires human approval.
        
        Args:
            action_type: Type of action (email, payment, whatsapp, linkedin)
            context: Action context/detadata
            
        Returns:
            True if approval required, False if auto-approved
        """
        rules = self.APPROVAL_RULES.get(action_type, {})
        require_approval = rules.get('require_approval', [])
        
        # Check each condition
        if action_type == 'email':
            if context.get('is_new_contact'):
                return True
            if context.get('recipient_count', 1) > 5:
                return True
            if context.get('has_attachment'):
                return True
            return False
        
        if action_type == 'payment':
            if context.get('is_new_payee'):
                return True
            if context.get('amount', 0) > 100:
                return True
            if context.get('is_one_time') and context.get('amount', 0) > 50:
                return True
            return False
        
        if action_type == 'whatsapp':
            return context.get('is_new_contact', False)
        
        if action_type == 'linkedin':
            return context.get('is_sales_content', False)
        
        return False
    
    def create_approval_request(
        self,
        action_type: str,
        action_details: Dict[str, Any],
        content: str,
        context: str
    ) -> Path:
        """
        Create an approval request file.
        
        Args:
            action_type: Type of action
            action_details: Action metadata
            content: Full content of email/message/post
            context: Why this action is needed
            
        Returns:
            Path to created approval file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        target = action_details.get('target', 'unknown').replace(' ', '_')[:20]
        filename = f'APPROVAL_{action_type.upper()}_{target}_{timestamp}.md'
        filepath = self.pending_approval / filename
        
        expires = (datetime.now() + timedelta(hours=24)).isoformat()
        
        # Determine priority
        priority = 'high' if action_details.get('is_urgent') else 'normal'
        
        content_md = f'''---
type: approval_request
action: {action_type}
created: {datetime.now().isoformat()}
expires: {expires}
status: pending
priority: {priority}
---

# Approval Required: {action_details.get('description', action_type)}

## Summary
{action_details.get('summary', 'Action requires human approval')}

## Details

| Field | Value |
|-------|-------|
| Action | {action_type} |
| Target | {action_details.get('target', 'N/A')} |
| Amount | {action_details.get('amount', 'N/A')} |
| Priority | {priority.upper()} |
| Created | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |
| Expires | {expires[:19].replace('T', ' ')} |

## Content

{content}

## Context

{context}

## Risk Assessment

- [ ] New contact/recipient
- [ ] Contains sensitive information
- [ ] Financial transaction
- [ ] Irreversible action
- [ ] Time-sensitive

## Actions

**To Approve:** Move this file to `/Approved/` folder.

**To Reject:** Move this file to `/Rejected/` folder and add reason.

**To Modify:** Edit this file and move back to `/Pending_Approval/`.

---

## Decision Log

| Timestamp | Action | By | Notes |
|-----------|--------|----|-------|
| | | | |
'''
        
        filepath.write_text(content_md, encoding='utf-8')
        return filepath
    
    def get_approved_actions(self) -> List[Path]:
        """
        Get all approved actions ready for execution.
        
        Returns:
            List of approved file paths
        """
        if not self.approved.exists():
            return []
        
        return [f for f in self.approved.iterdir() if f.is_file() and f.suffix == '.md']
    
    def execute_approved_action(self, filepath: Path) -> Dict[str, Any]:
        """
        Execute an approved action.
        
        Args:
            filepath: Path to approved action file
            
        Returns:
            Execution result
        """
        result = {
            'status': 'error',
            'action_type': None,
            'error': None
        }
        
        try:
            # Read the file
            content = filepath.read_text(encoding='utf-8')
            
            # Parse frontmatter to get action type
            action_type = self._extract_frontmatter_value(content, 'action')
            result['action_type'] = action_type
            
            if not action_type:
                result['error'] = 'Could not determine action type'
                return result
            
            # Log the execution
            self._log_execution(filepath.name, action_type, 'executed')
            
            # Move to Done folder
            dest = self.done / filepath.name
            shutil.move(str(filepath), str(dest))
            
            result['status'] = 'success'
            result['destination'] = str(dest)
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def reject_action(self, filepath: Path, reason: str) -> Dict[str, Any]:
        """
        Reject an action.
        
        Args:
            filepath: Path to action file
            reason: Rejection reason
            
        Returns:
            Result dict
        """
        result = {
            'status': 'error',
            'error': None
        }
        
        try:
            # Add rejection reason to file
            content = filepath.read_text(encoding='utf-8')
            content += f'\n\n## Rejected\n\n**Reason:** {reason}\n**At:** {datetime.now().isoformat()}'
            
            # Move to Rejected folder
            dest = self.rejected / filepath.name
            shutil.move(str(filepath), str(dest))
            
            # Log rejection
            self._log_execution(filepath.name, 'rejected', reason)
            
            result['status'] = 'success'
            result['destination'] = str(dest)
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def check_expired_approvals(self) -> List[Path]:
        """
        Check for expired approval requests.
        
        Returns:
            List of expired file paths
        """
        expired = []
        
        if not self.pending_approval.exists():
            return expired
        
        for filepath in self.pending_approval.iterdir():
            if not filepath.is_file() or filepath.suffix != '.md':
                continue
            
            content = filepath.read_text(encoding='utf-8')
            expires = self._extract_frontmatter_value(content, 'expires')
            
            if expires:
                try:
                    expires_dt = datetime.fromisoformat(expires)
                    if datetime.now() > expires_dt:
                        expired.append(filepath)
                except Exception:
                    pass
        
        return expired
    
    def _extract_frontmatter_value(self, content: str, key: str) -> Optional[str]:
        """Extract a value from YAML frontmatter."""
        lines = content.split('\n')
        in_frontmatter = False
        
        for line in lines:
            if line.strip() == '---':
                if not in_frontmatter:
                    in_frontmatter = True
                else:
                    break
            elif in_frontmatter and line.startswith(f'{key}:'):
                return line.split(':', 1)[1].strip()
        
        return None
    
    def _log_execution(self, filename: str, action_type: str, status: str):
        """Log action execution."""
        log_file = self.logs / f'approvals_{datetime.now().strftime("%Y-%m-%d")}.json'
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'file': filename,
            'action_type': action_type,
            'status': status
        }
        
        # Load existing logs
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            except Exception:
                logs = []
        
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')


def main():
    """Test approval workflow."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Approval Workflow')
    parser.add_argument('--vault', type=str, default='../vault',
                       help='Path to Obsidian vault')
    
    args = parser.parse_args()
    vault_path = Path(args.vault).resolve()
    
    workflow = ApprovalWorkflow(str(vault_path))
    
    # Test: Check for approved actions
    approved = workflow.get_approved_actions()
    print(f'Approved actions: {len(approved)}')
    
    for action in approved:
        print(f'  - {action.name}')
        result = workflow.execute_approved_action(action)
        print(f'    Result: {result}')
    
    # Test: Check expired approvals
    expired = workflow.check_expired_approvals()
    if expired:
        print(f'Expired approvals: {len(exproved)}')
        for e in expired:
            print(f'  - {e.name}')


if __name__ == '__main__':
    main()
