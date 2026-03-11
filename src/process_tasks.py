"""
Process Tasks Script

Simple script to trigger Qwen Code for processing pending tasks.
This bridges the gap between Bronze (manual) and Silver (automated) tiers.
"""

import subprocess
import sys
from pathlib import Path


def main():
    vault_path = Path(__file__).parent.parent / 'vault'
    needs_action = vault_path / 'Needs_Action'

    print("Vault path:", vault_path)
    print("Needs_Action path:", needs_action)
    
    # Get pending tasks
    pending = list(needs_action.glob('*.md'))
    
    if not pending:
        print('No pending tasks in Needs_Action folder.')
        return
    
    print(f'Found {len(pending)} pending task(s):')
    for task in pending:
        print(f'  - {task.name}')
    
    print('\nStarting Qwen Code for processing...')
    print('Press Ctrl+C when done.\n')
    
    # Create processing prompt
    prompt = f'''## Task Processing Request

Please process the following pending tasks in the Obsidian vault:

'''
    for task in pending:
        prompt += f'- {task.name}\n'
    
    prompt += '''
**Instructions:**

1. Read each task file in /Needs_Action/
2. Read the Company_Handbook.md for rules and guidelines
3. Read the Business_Goals.md for context
4. For each task:
   - Create a plan in /Plans/ with:
     - Clear objectives
     - Step-by-step actions with checkboxes
     - Required approvals flagged
   - Update the Dashboard.md with current status
   - For tasks requiring human approval:
     - Create approval request in /Pending_Approval/
   - For completed tasks:
     - Move to /Done/ folder
     - Log actions taken

**Remember:**
- Follow the Company Handbook rules
- Flag payments > $100 for approval
- Flag new contacts for approval
- Log all actions taken
'''
    
    prompt_file = vault_path / '.qwen_prompt.md'
    # prompt_file.write_text(prompt, encoding='utf-8')
    
    print(f'Processing prompt saved to: {prompt_file}')
    print('\nOpening Qwen Code...\n')
    
    # Try to run qwen code
    try:
        # Run qwen code interactively
        subprocess.run(['qwen', '--prompt', prompt_file], check=False)
    except FileNotFoundError:
        print('Qwen Code command not found.')
        print(f'\nPlease run Qwen Code manually with the prompt file:')
        print(f'  qwen --prompt "{prompt_file}"')
        print('\nOr open the prompt file and copy its contents to Qwen Code.')
    except Exception as e:
        print(f'Error running Qwen Code: {e}')
        print(f'\nPrompt file ready at: {prompt_file}')


if __name__ == '__main__':
    main()
