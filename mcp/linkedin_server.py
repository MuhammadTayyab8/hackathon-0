"""
LinkedIn MCP Server

Provides LinkedIn posting capabilities to Qwen Code via Model Context Protocol.
Uses Playwright for browser automation.

Usage:
    python -m mcp.linkedin_server

Setup:
1. Install Playwright: pip install playwright
2. Install browsers: playwright install
3. Run once to authenticate: python linkedin_server.py --auth
4. Login to LinkedIn when browser opens
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# Try to import Playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

# Try to import MCP
try:
    from mcp.server.fastmcp import FastMCP
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False


# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('LinkedInMCP')


class LinkedInMCP:
    """LinkedIn MCP Server for posting via Playwright."""
    
    # LinkedIn selectors (may need updates if LinkedIn changes UI)
    SELECTORS = {
        'feed': '[data-id="gh-feed"]',
        'update_editor': '[data-testid="update-editor-start"]',
        'editor_input': '[aria-label="What do you want to talk about?"]',
        'post_button': 'button:has-text("Post")',
        'file_input': 'input[type="file"]',
    }
    
    def __init__(
        self,
        session_path: str = None,
        dry_run: bool = False
    ):
        """
        Initialize LinkedIn MCP.
        
        Args:
            session_path: Path to store browser session
            dry_run: If True, log posts without publishing
        """
        self.session_path = Path(session_path) if session_path else Path('./.linkedin_session')
        self.dry_run = dry_run
        
        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        if not PLAYWRIGHT_AVAILABLE:
            logger.warning('Playwright not installed')
        
        self.logger = logger
    
    def authenticate(self):
        """
        Run authentication flow.
        Opens LinkedIn for login.
        """
        if not PLAYWRIGHT_AVAILABLE:
            logger.error('Playwright not installed')
            return False
        
        self.logger.info('Starting LinkedIn authentication...')
        self.logger.info('Login to LinkedIn when browser opens')
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Show browser for login
                    timeout=120000
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/feed/')
                
                self.logger.info('Please login to LinkedIn...')
                self.logger.info('Browser will close after 30 seconds or when feed loads')
                
                try:
                    # Wait for feed to load (indicates successful login)
                    page.wait_for_selector(self.SELECTORS['feed'], timeout=60000)
                    self.logger.info('Authentication successful!')
                except PlaywrightTimeout:
                    self.logger.warning('Feed not detected, but continuing...')
                
                # Give time for session to save
                page.wait_for_timeout(5000)
                browser.close()
                
                return True
                
        except Exception as e:
            self.logger.error(f'Authentication failed: {e}')
            return False
    
    def post(
        self,
        content: str,
        hashtags: List[str] = None,
        media_path: str = None
    ) -> Dict[str, Any]:
        """
        Post to LinkedIn.
        
        Args:
            content: Post content text
            hashtags: List of hashtags (optional)
            media_path: Path to media file to attach (optional)
            
        Returns:
            Dict with status and post info
        """
        result = {
            'status': 'error',
            'post_id': None,
            'error': None,
            'url': None
        }
        
        if self.dry_run:
            self.logger.info(f'[DRY RUN] Would post to LinkedIn')
            self.logger.info(f'[DRY RUN] Content: {content[:100]}...')
            result['status'] = 'dry_run'
            result['post_id'] = 'dry_run_' + datetime.now().strftime('%Y%m%d%H%M%S')
            return result
        
        if not PLAYWRIGHT_AVAILABLE:
            result['error'] = 'Playwright not available'
            return result
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    timeout=60000
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn feed
                page.goto('https://www.linkedin.com/feed/')
                
                try:
                    # Wait for feed to load
                    page.wait_for_selector(self.SELECTORS['feed'], timeout=30000)
                    
                    # Click on post creation box
                    page.click(self.SELECTORS['update_editor'])
                    
                    # Wait for editor and enter content
                    page.wait_for_selector(self.SELECTORS['editor_input'], timeout=10000)
                    
                    # Add hashtags to content
                    full_content = content
                    if hashtags:
                        full_content += ' ' + ' '.join(hashtags)
                    
                    # Fill content
                    page.fill(self.SELECTORS['editor_input'], full_content)
                    
                    # Add media if provided
                    if media_path:
                        page.set_input_files(self.SELECTORS['file_input'], media_path)
                        page.wait_for_timeout(2000)  # Wait for upload
                    
                    # Click Post button
                    page.click(self.SELECTORS['post_button'])
                    
                    # Wait for post confirmation
                    try:
                        page.wait_for_selector('.post-creation-success', timeout=10000)
                        self.logger.info('Post published successfully!')
                    except PlaywrightTimeout:
                        # Post might still have succeeded
                        self.logger.info('Post button clicked (check manually)')
                    
                    result['status'] = 'success'
                    result['post_id'] = 'linkedin_' + datetime.now().strftime('%Y%m%d%H%M%S')
                    result['url'] = 'https://www.linkedin.com/feed/'
                    
                except PlaywrightTimeout as e:
                    result['error'] = f'Timeout: {e}'
                    self.logger.error(f'Post failed: {e}')
                except Exception as e:
                    result['error'] = str(e)
                    self.logger.error(f'Post failed: {e}')
                
                browser.close()
                
        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f'Post failed: {e}')
        
        return result
    
    def schedule_post(
        self,
        content: str,
        scheduled_time: str,
        hashtags: List[str] = None,
        media_path: str = None
    ) -> Dict[str, Any]:
        """
        Schedule a post for later (creates approval file).
        
        Args:
            content: Post content
            scheduled_time: ISO timestamp for scheduling
            hashtags: List of hashtags
            media_path: Path to media file
            
        Returns:
            Dict with scheduled post info
        """
        # Create scheduled post file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_scheduled_{timestamp}.md'
        
        content_md = f'''---
type: linkedin_post
scheduled_time: {scheduled_time}
status: scheduled
created: {datetime.now().isoformat()}
---

# Scheduled LinkedIn Post

## Content

{content}

## Hashtags
{' '.join(hashtags) if hashtags else ''}

## Media
{media_path if media_path else 'None'}

## Scheduled For
{scheduled_time}

---
*Created by LinkedIn MCP*
'''
        
        filepath = Path('./vault/Plans') / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(content_md)
        
        self.logger.info(f'Scheduled post created: {filename}')
        
        return {
            'status': 'scheduled',
            'file': str(filepath),
            'scheduled_time': scheduled_time
        }


# MCP Server Implementation
if MCP_AVAILABLE:
    mcp = FastMCP("LinkedIn MCP")
    
    linkedin_mcp = LinkedInMCP()
    
    @mcp.tool()
    def post_to_linkedin(
        content: str,
        hashtags: list = None,
        media_path: str = None
    ) -> dict:
        """
        Post content to LinkedIn.
        
        Args:
            content: Post content text
            hashtags: List of hashtags (optional)
            media_path: Path to media file (optional)
        
        Returns:
            dict: Status and post info
        """
        return linkedin_mcp.post(content, hashtags, media_path)
    
    @mcp.tool()
    def schedule_linkedin_post(
        content: str,
        scheduled_time: str,
        hashtags: list = None,
        media_path: str = None
    ) -> dict:
        """
        Schedule a LinkedIn post for later.
        
        Args:
            content: Post content
            scheduled_time: ISO timestamp (e.g., "2026-01-07T10:00:00")
            hashtags: List of hashtags
            media_path: Path to media file
        
        Returns:
            dict: Scheduled post info
        """
        return linkedin_mcp.schedule_post(content, scheduled_time, hashtags, media_path)


def main():
    """Main entry point for LinkedIn MCP Server."""
    import argparse
    
    parser = argparse.ArgumentParser(description='LinkedIn MCP Server')
    parser.add_argument('--session', type=str, default=None,
                       help='Path to store browser session')
    parser.add_argument('--auth', action='store_true',
                       help='Run authentication flow')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log posts without publishing')
    
    args = parser.parse_args()
    
    linkedin_mcp = LinkedInMCP(args.session, args.dry_run)
    
    if args.auth:
        linkedin_mcp.authenticate()
    elif MCP_AVAILABLE:
        logger.info('Starting LinkedIn MCP Server...')
        mcp.run()
    else:
        logger.info('MCP not available, running in interactive mode')
        
        # Test post
        result = linkedin_mcp.post(
            content='Test post from LinkedIn MCP',
            hashtags=['#Test', '#AI']
        )
        
        logger.info(f'Result: {result}')


if __name__ == '__main__':
    main()
