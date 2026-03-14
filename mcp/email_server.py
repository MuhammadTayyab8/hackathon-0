"""
Email MCP Server

Provides email sending capabilities to Qwen Code via Model Context Protocol.
Supports Gmail API for sending emails.

Usage:
    python -m mcp.email_server

Configuration:
    Set GMAIL_CREDENTIALS environment variable to path of credentials.json
    Run gmail_watcher.py --auth first to authenticate
"""

import os
import base64
import json
import logging
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from typing import Optional, List, Dict, Any

# Try to import required libraries
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

# Try to import MCP
try:
    from mcp.server.fastmcp import FastMCP
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    # Fallback: simple function-based API
    print("MCP not available, using fallback mode")


# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('EmailMCP')


class EmailMCP:
    """Email MCP Server for sending emails via Gmail API."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send']
    
    def __init__(
        self,
        credentials_path: str = 'credentials.json',
        token_path: str = 'token.json',
        dry_run: bool = False
    ):
        """
        Initialize Email MCP.
        
        Args:
            credentials_path: Path to Gmail OAuth credentials
            token_path: Path to store OAuth token
            dry_run: If True, log emails without sending
        """
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.dry_run = dry_run
        self.service = None
        
        if not GOOGLE_AVAILABLE:
            logger.warning('Google API libraries not installed')
    
    def _get_credentials(self) -> Optional[Credentials]:
        """Get or refresh OAuth credentials."""
        creds = None
        
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    self.token_path, self.SCOPES
                )
            except Exception as e:
                logger.warning(f'Failed to load token: {e}')
                creds = None
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    logger.warning(f'Token refresh failed: {e}')
                    return None
            else:
                logger.error('No valid credentials. Run gmail_watcher.py --auth first.')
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
            return False
        
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info('Connected to Gmail API')
            return True
        except Exception as e:
            logger.error(f'Failed to connect: {e}')
            return False
    
    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        cc: str = None,
        bcc: str = None,
        attachments: List[str] = None
    ) -> Dict[str, Any]:
        """
        Send an email via Gmail API.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text or HTML)
            cc: CC recipient (optional)
            bcc: BCC recipient (optional)
            attachments: List of file paths to attach (optional)
            
        Returns:
            Dict with status and message_id
        """
        result = {
            'status': 'error',
            'message_id': None,
            'error': None
        }
        
        if self.dry_run:
            logger.info(f'[DRY RUN] Would send email to {to}')
            logger.info(f'[DRY RUN] Subject: {subject}')
            result['status'] = 'dry_run'
            result['message_id'] = 'dry_run_' + datetime.now().strftime('%Y%m%d%H%M%S')
            return result
        
        if not self._connect():
            result['error'] = 'Failed to connect to Gmail API'
            return result
        
        try:
            # Create message
            message = self._create_message(to, subject, body, cc, bcc, attachments)
            
            # Send message
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            result['status'] = 'success'
            result['message_id'] = sent_message['id']
            logger.info(f'Email sent to {to}, message ID: {sent_message["id"]}')
            
            return result
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f'Failed to send email: {e}')
            return result
    
    def _create_message(
        self,
        to: str,
        subject: str,
        body: str,
        cc: str = None,
        bcc: str = None,
        attachments: List[str] = None
    ) -> Dict[str, Any]:
        """Create MIME message and encode for Gmail API."""
        message = MIMEMultipart()
        message['to'] = to
        message['from'] = 'me'
        message['subject'] = subject
        
        if cc:
            message['cc'] = cc
        if bcc:
            message['bcc'] = bcc
        
        # Add body
        message.attach(MIMEText(body, 'html' if '<' in body else 'plain'))
        
        # Add attachments
        if attachments:
            for file_path in attachments:
                self._attach_file(message, file_path)
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        return {'raw': raw_message}
    
    def _attach_file(self, message: MIMEMultipart, file_path: str):
        """Attach a file to the message."""
        try:
            with open(file_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{Path(file_path).name}"'
            )
            message.attach(part)
            logger.info(f'Attached: {file_path}')
        except Exception as e:
            logger.error(f'Failed to attach {file_path}: {e}')
            raise


# MCP Server Implementation
if MCP_AVAILABLE:
    mcp = FastMCP("Email MCP")
    
    email_mcp = EmailMCP()
    
    @mcp.tool()
    def send_email(
        to: str,
        subject: str,
        body: str,
        cc: str = None,
        bcc: str = None,
        attachments: list = None
    ) -> dict:
        """
        Send an email via Gmail.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            cc: CC recipient (optional)
            bcc: BCC recipient (optional)
            attachments: List of file paths to attach
        
        Returns:
            dict: Status and message_id
        """
        return email_mcp.send_email(to, subject, body, cc, bcc, attachments)
    
    @mcp.tool()
    def check_email_approval(file_path: str) -> dict:
        """
        Check if an email action has been approved.
        
        Args:
            file_path: Path to approval file
        
        Returns:
            dict: Approval status
        """
        path = Path(file_path)
        if not path.exists():
            return {'approved': False, 'error': 'File not found'}
        
        # Check if in Approved folder
        if 'Approved' in str(path):
            return {'approved': True}
        
        return {'approved': False, 'reason': 'Not in Approved folder'}


def main():
    """Main entry point for Email MCP Server."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Email MCP Server')
    parser.add_argument('--credentials', type=str, default='credentials.json',
                       help='Path to Gmail credentials')
    parser.add_argument('--token', type=str, default='token.json',
                       help='Path to OAuth token')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log emails without sending')
    
    args = parser.parse_args()
    
    if MCP_AVAILABLE:
        logger.info('Starting Email MCP Server...')
        mcp.run()
    else:
        # Fallback: interactive mode
        logger.info('MCP not available, running in interactive mode')
        
        email_mcp = EmailMCP(
            args.credentials,
            args.token,
            args.dry_run
        )
        
        # Test send
        result = email_mcp.send_email(
            to='test@example.com',
            subject='Test Email',
            body='This is a test email from Email MCP.'
        )
        
        logger.info(f'Result: {result}')


if __name__ == '__main__':
    main()
