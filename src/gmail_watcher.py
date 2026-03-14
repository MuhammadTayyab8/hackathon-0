"""
Gmail Watcher Module

Monitors Gmail for new unread messages and creates action files.
Uses Gmail API for accessing emails.

Setup Instructions:
1. Go to Google Cloud Console (console.cloud.google.com)
2. Create new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials.json to project root
6. Run: python gmail_watcher.py --auth
7. Sign in and grant permissions

Silver Tier Features:
- Priority keyword detection
- Known contact auto-approval flagging
- Full email content extraction
"""

import os
import base64
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from .base_watcher import BaseWatcher

# Try to import Google libraries, handle if not installed
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import client_secrets
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport.requests import Request
    from google.auth.exceptions import RefreshError
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail for new unread and important messages.
    Creates action files in the Needs_Action folder.
    """
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(
        self, 
        vault_path: str,
        credentials_path: str = 'credentials.json',
        token_path: str = 'token.json',
        check_interval: int = 120,
        dry_run: bool = False
    ):
        """
        Initialize Gmail Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail API credentials.json
            token_path: Path to store OAuth token
            check_interval: Seconds between checks (default: 120)
            dry_run: If True, log actions without creating files
        """
        super().__init__(vault_path, check_interval)
        
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.dry_run = dry_run
        self.service = None
        
        # Keywords that indicate high priority
        self.priority_keywords = [
            'urgent', 'asap', 'invoice', 'payment', 
            'important', 'action required', 'deadline'
        ]
        
        if not GOOGLE_AVAILABLE:
            self.logger.warning('Google API libraries not installed. Run: pip install -e .[gmail]')
        
    def authenticate(self):
        """
        Run OAuth2 authentication flow.
        Execute this once to generate token.json
        """
        if not GOOGLE_AVAILABLE:
            self.logger.error('Google API libraries not installed')
            return False
            
        if not self.credentials_path.exists():
            self.logger.error(f'Credentials file not found: {self.credentials_path}')
            self.logger.info('Download credentials.json from Google Cloud Console')
            return False
        
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                self.credentials_path, self.SCOPES
            )
            creds = flow.run_local_server(port=0)
            
            # Save credentials
            self.token_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
            
            self.logger.info('Authentication successful! Token saved.')
            return True
            
        except Exception as e:
            self.logger.error(f'Authentication failed: {e}')
            return False
    
    def _get_credentials(self) -> Optional[Credentials]:
        """Get or refresh OAuth credentials."""
        creds = None
        
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    self.token_path, self.SCOPES
                )
            except Exception as e:
                self.logger.warning(f'Failed to load token: {e}')
                creds = None
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except RefreshError:
                    self.logger.warning('Token expired, re-authentication required')
                    return None
            else:
                return None
            
            # Save refreshed credentials
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
        
        return creds
    
    def _connect(self) -> bool:
        """Connect to Gmail API."""
        if not GOOGLE_AVAILABLE:
            return False
            
        creds = self._get_credentials()
        if not creds:
            self.logger.error('No valid credentials. Run: python gmail_watcher.py --auth')
            return False
        
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Connected to Gmail API')
            return True
        except Exception as e:
            self.logger.error(f'Failed to connect to Gmail API: {e}')
            return False
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread and important emails.
        
        Returns:
            List of message dictionaries
        """
        if not self._connect():
            return []
        
        try:
            # Search for unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            new_messages = []
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    new_messages.append(msg)
                    self.processed_ids.add(msg['id'])
            
            return new_messages
            
        except HttpError as e:
            self.logger.error(f'Gmail API error: {e}')
            return []
        except Exception as e:
            self.logger.error(f'Error checking for updates: {e}')
            return []
    
    def _decode_message(self, service, user_id: str, msg_id: str) -> Dict[str, str]:
        """
        Decode a Gmail message.
        
        Args:
            service: Gmail API service
            user_id: User ID (usually 'me')
            msg_id: Message ID
            
        Returns:
            Dictionary with from, to, subject, date, body
        """
        try:
            message = service.users().messages().get(
                userId=user_id, 
                id=msg_id,
                format='full'
            ).execute()
            
            headers = {h['name']: h['value'] for h in message['payload']['headers']}
            
            # Get body
            body = ''
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            body = base64.urlsafe_b64decode(
                                part['body']['data']
                            ).decode('utf-8')
                            break
            elif 'body' in message['payload']:
                if 'data' in message['payload']['body']:
                    body = base64.urlsafe_b64decode(
                        message['payload']['body']['data']
                    ).decode('utf-8')
            
            return {
                'id': msg_id,
                'from': headers.get('From', 'Unknown'),
                'to': headers.get('To', ''),
                'subject': headers.get('Subject', 'No Subject'),
                'date': headers.get('Date', ''),
                'body': body,
                'snippet': message.get('snippet', '')
            }
            
        except Exception as e:
            self.logger.error(f'Error decoding message {msg_id}: {e}')
            return None
    
    def _is_priority(self, message: Dict[str, str]) -> bool:
        """Check if message contains priority keywords."""
        text = f"{message['subject']} {message['snippet']}".lower()
        return any(keyword in text for keyword in self.priority_keywords)
    
    def create_action_file(self, message: Dict[str, Any]) -> Optional[Path]:
        """
        Create an action file for an email.
        
        Args:
            message: Gmail message dict from API
            
        Returns:
            Path to created file, or None if failed
        """
        # Fetch full message
        full_message = self._decode_message(self.service, 'me', message['id'])
        if not full_message:
            return None
        
        # Determine priority
        priority = 'high' if self._is_priority(full_message) else 'normal'
        
        # Generate filename
        filename = self._generate_filename('EMAIL', message['id'][:8])
        filepath = self.needs_action / filename
        
        # Create content
        from_email = full_message['from'].replace('<', '(').replace('>', ')')
        
        content = f'''{self._create_frontmatter(
            item_type='email',
            message_id=message['id'],
            sender=from_email,
            subject=full_message['subject'],
            priority=priority
        )}

## Email Details

- **From:** {full_message['from']}
- **Subject:** {full_message['subject']}
- **Date:** {full_message['date']}
- **Priority:** {priority.upper()}

## Content

{full_message['snippet']}

{full_message['body'][:2000] if full_message['body'] else '*Full content available in Gmail*'}

## Suggested Actions

- [ ] Read and understand the email
- [ ] Reply if necessary
- [ ] Archive after processing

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
    """Main entry point for Gmail Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Gmail Watcher for AI Employee')
    parser.add_argument('--vault', type=str, default='../vault', 
                       help='Path to Obsidian vault')
    parser.add_argument('--credentials', type=str, default='credentials.json',
                       help='Path to Gmail credentials.json')
    parser.add_argument('--token', type=str, default='token.json',
                       help='Path to store OAuth token')
    parser.add_argument('--interval', type=int, default=120,
                       help='Check interval in seconds')
    parser.add_argument('--auth', action='store_true',
                       help='Run authentication flow')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log actions without creating files')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault).resolve()
    
    if args.auth:
        watcher = GmailWatcher(
            str(vault_path),
            args.credentials,
            args.token
        )
        watcher.authenticate()
    else:
        watcher = GmailWatcher(
            str(vault_path),
            args.credentials,
            args.token,
            args.interval,
            args.dry_run
        )
        watcher.run()


if __name__ == '__main__':
    main()
