"""
WhatsApp Watcher Module

Monitors WhatsApp Web for new messages containing priority keywords.
Uses Playwright for browser automation.

Setup Instructions:
1. Install Playwright: pip install playwright
2. Install browsers: playwright install
3. Run once to authenticate: python whatsapp_watcher.py --auth
4. Scan QR code when prompted
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for new messages.
    Creates action files for messages containing priority keywords.
    """
    
    # Keywords that indicate high priority
    PRIORITY_KEYWORDS = [
        'urgent', 'asap', 'invoice', 'payment', 
        'help', 'pricing', 'quote', 'order',
        'deadline', 'emergency'
    ]
    
    # WhatsApp Web selectors (may need updates if WhatsApp changes UI)
    SELECTORS = {
        'chat_list': '[data-testid="chat-list"]',
        'search': '[data-testid="search"]',
        'compose_input': '[data-testid="compose-input"]',
        'send_button': '[data-testid="compose-btn-send"]',
    }
    
    def __init__(
        self,
        vault_path: str,
        session_path: str = None,
        check_interval: int = 30,
        dry_run: bool = False
    ):
        """
        Initialize WhatsApp Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to store browser session (for persistent login)
            check_interval: Seconds between checks (default: 30)
            dry_run: If True, log actions without creating files
        """
        super().__init__(vault_path, check_interval)
        
        self.session_path = Path(session_path) if session_path else self.vault_path / '.whatsapp_session'
        self.dry_run = dry_run
        
        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        if not PLAYWRIGHT_AVAILABLE:
            self.logger.warning('Playwright not installed. Run: pip install playwright && playwright install')
        
        self.logger.info(f'Session path: {self.session_path}')
    
    def authenticate(self):
        """
        Run authentication flow.
        Opens WhatsApp Web for QR code scan.
        """
        if not PLAYWRIGHT_AVAILABLE:
            self.logger.error('Playwright not installed')
            return False
        
        self.logger.info('Starting WhatsApp authentication...')
        self.logger.info('Scan QR code when prompted')
        self.logger.info('Session will be saved for future use')
        self.logger.info('You have 3 minutes to scan the QR code')
        self.logger.info('TIP: Open WhatsApp > Linked Devices > Link a Device')

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Show browser for QR scan
                    timeout=180000  # 3 minutes for QR scan
                )

                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://web.whatsapp.com')

                self.logger.info('Waiting for WhatsApp Web to load...')
                self.logger.info('Please scan QR code with WhatsApp mobile app')

                # Wait for chat list (indicates successful login)
                try:
                    page.wait_for_selector(self.SELECTORS['chat_list'], timeout=180000)
                    self.logger.info('Authentication successful!')
                    self.logger.info('Session saved. Browser will close in 5 seconds...')
                    page.wait_for_timeout(5000)
                except PlaywrightTimeout:
                    self.logger.error('QR code scan timed out after 3 minutes')
                    self.logger.info('Try again or check if already logged in')
                    return False

                browser.close()
                return True
                
        except Exception as e:
            self.logger.error(f'Authentication failed: {e}')
            return False
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread messages with priority keywords.
        
        Returns:
            List of message dictionaries
        """
        if not PLAYWRIGHT_AVAILABLE:
            return []
        
        messages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with saved session
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Use headless=False for better compatibility
                    timeout=60000
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to WhatsApp Web
                self.logger.info('Loading WhatsApp Web...')
                page.goto('https://web.whatsapp.com', wait_until='networkidle', timeout=60000)
                
                # Wait a bit for page to fully load
                page.wait_for_timeout(5000)
                
                # Take screenshot for debugging
                screenshot_path = self.logs / 'whatsapp_debug.png'
                page.screenshot(path=str(screenshot_path))
                self.logger.info(f'Screenshot saved: {screenshot_path}')
                
                try:
                    # Wait for chat list
                    page.wait_for_selector(self.SELECTORS['chat_list'], timeout=30000)
                    self.logger.info('WhatsApp Web loaded successfully')
                    
                    # Find chats with unread messages
                    # WhatsApp marks unread with aria-label containing "unread"
                    unread_chats = page.query_selector_all('[aria-label*="unread"]')
                    
                    self.logger.info(f'Found {len(unread_chats)} unread chat(s)')
                    
                    for chat in unread_chats:
                        try:
                            # Extract chat info
                            chat_text = chat.inner_text()
                            lines = chat_text.split('\n')
                            
                            # First line is usually contact name, second is message preview
                            contact = lines[0] if len(lines) > 0 else 'Unknown'
                            message_preview = lines[1] if len(lines) > 1 else ''
                            
                            # Check for priority keywords
                            message_lower = message_preview.lower()
                            is_priority = any(
                                keyword in message_lower 
                                for keyword in self.PRIORITY_KEYWORDS
                            )
                            
                            # Only process priority messages or all unread
                            if is_priority or True:  # Process all unread for now
                                messages.append({
                                    'contact': contact,
                                    'message': message_preview,
                                    'is_priority': is_priority,
                                    'timestamp': datetime.now().isoformat()
                                })
                                
                                self.logger.info(f'Message from {contact}: {message_preview[:50]}...')
                            
                        except Exception as e:
                            self.logger.warning(f'Error processing chat: {e}')
                            continue
                    
                except PlaywrightTimeout:
                    self.logger.error('Failed to load WhatsApp Web - chat list not found')
                    self.logger.info('This usually means: 1) Not logged in, 2) Session expired, or 3) Slow connection')
                    self.logger.info('Try re-authenticating: python whatsapp_watcher.py --auth')
                    # Save screenshot for debugging
                    error_screenshot = self.logs / 'whatsapp_error.png'
                    page.screenshot(path=str(error_screenshot))
                    self.logger.info(f'Error screenshot saved: {error_screenshot}')
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f'Error checking WhatsApp: {e}')
        
        return messages
    
    def create_action_file(self, message: Dict[str, Any]) -> Optional[Path]:
        """
        Create an action file for a WhatsApp message.
        
        Args:
            message: Message dictionary from check_for_updates
            
        Returns:
            Path to created file, or None if failed
        """
        # Generate safe identifier from contact name
        contact_safe = message['contact'].replace(' ', '_').replace('+', '')[:20]
        filename = self._generate_filename('WHATSAPP', contact_safe)
        filepath = self.needs_action / filename
        
        priority = 'high' if message['is_priority'] else 'normal'
        
        # Create content
        content = f'''{self._create_frontmatter(
            item_type='whatsapp',
            contact=message['contact'],
            priority=priority,
            is_new_contact='unknown'
        )}

## Message Details

- **From:** {message['contact']}
- **Received:** {message['timestamp']}
- **Priority:** {priority.upper()}
- **Keywords:** {'Yes' if message['is_priority'] else 'None detected'}

## Message Content

{message['message']}

## Suggested Actions

- [ ] Read and understand the message
- [ ] Check if contact is known (see Company_Handbook.md)
- [ ] Draft response following WhatsApp Management Skill
- [ ] Send response (approval required for new contacts)
- [ ] Mark as read in WhatsApp

## Contact Info

- **Name:** {message['contact']}
- **Type:** {'Priority (keyword detected)' if message['is_priority'] else 'Normal'}
- **Known Contact:** [ ] Yes [ ] No - Check Company Handbook

## Notes

'''
        
        if self.dry_run:
            self.logger.info(f'[DRY RUN] Would create: {filepath.name}')
            return None
        
        try:
            filepath.write_text(content, encoding='utf-8')
            return filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None


def main():
    """Main entry point for WhatsApp Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(description='WhatsApp Watcher for AI Employee')
    parser.add_argument('--vault', type=str, default='../vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--session', type=str, default=None,
                       help='Path to store browser session')
    parser.add_argument('--interval', type=int, default=30,
                       help='Check interval in seconds')
    parser.add_argument('--auth', action='store_true',
                       help='Run authentication flow (QR scan)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log actions without creating files')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault).resolve()
    
    if args.auth:
        watcher = WhatsAppWatcher(str(vault_path), args.session)
        watcher.authenticate()
    else:
        watcher = WhatsAppWatcher(
            str(vault_path),
            args.session,
            args.interval,
            args.dry_run
        )
        watcher.run()


if __name__ == '__main__':
    main()
