#!/usr/bin/env python3
"""
LinkedIn Auto Posting Agent
Main entry point for posting content to LinkedIn.
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
import logging

from linkedin_client import LinkedInClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LinkedInAgent:
    """Agent for automated LinkedIn posting."""

    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.client = LinkedInClient(config_path)
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)

    def _load_config(self) -> dict:
        """Load configuration from JSON file."""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        raise FileNotFoundError(
            f"Config file not found: {self.config_path}\n"
            "Copy config.example.json to config.json and fill in your credentials."
        )

    def _log_post(self, text: str, template: str, success: bool, error: str = ""):
        """Log posting activity."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "template": template,
            "text_preview": text[:100] + "..." if len(text) > 100 else text,
            "success": success,
            "error": error
        }

        log_file = self.logs_dir / f"posts_{datetime.now().strftime('%Y-%m')}.json"

        logs = []
        if log_file.exists():
            with open(log_file, "r", encoding="utf-8") as f:
                logs = json.load(f)

        logs.append(log_entry)

        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)

    def _apply_template(self, text: str, template_name: str) -> str:
        """Apply a template to the post text."""
        templates = self.config.get("templates", {})
        template = templates.get(template_name, {})

        prefix = template.get("prefix", "")
        suffix = template.get("suffix", "")

        return f"{prefix}\n\n{text}{suffix}"

    def _add_hashtags(self, text: str) -> str:
        """Add configured hashtags to the post."""
        hashtags = self.config.get("posting", {}).get("hashtags", [])
        if hashtags:
            hashtag_str = " ".join(f"#{tag}" for tag in hashtags)
            return f"{text}\n\n{hashtag_str}"
        return text

    def _add_signature(self, text: str) -> str:
        """Add signature to the post."""
        signature = self.config.get("posting", {}).get("signature", "")
        if signature:
            return f"{text}{signature}"
        return text

    def setup(self):
        """Run initial setup and authentication."""
        logger.info("Starting LinkedIn Agent setup...")

        if self.client.is_authenticated():
            user = self.client.get_user_info()
            logger.info(f"Already authenticated as: {user.get('name', 'Unknown')}")
            return True

        logger.info("Starting authentication flow...")
        if self.client.authenticate():
            user = self.client.get_user_info()
            logger.info(f"Successfully authenticated as: {user.get('name', 'Unknown')}")
            return True

        logger.error("Authentication failed")
        return False

    def post(
        self,
        text: str,
        template: Optional[str] = None,
        image: Optional[str] = None,
        add_hashtags: bool = True,
        add_signature: bool = True,
        dry_run: bool = False
    ) -> bool:
        """
        Create a LinkedIn post.

        Args:
            text: The main post content
            template: Name of template to apply (event_announcement, update, reminder)
            image: Path to image file to include
            add_hashtags: Whether to add configured hashtags
            add_signature: Whether to add signature
            dry_run: If True, only preview without posting

        Returns:
            True if successful, False otherwise
        """
        # Check authentication
        if not self.client.is_authenticated():
            logger.error("Not authenticated. Run 'agent.py setup' first.")
            return False

        # Build the post
        final_text = text

        if template:
            final_text = self._apply_template(final_text, template)

        if add_hashtags:
            final_text = self._add_hashtags(final_text)

        if add_signature:
            final_text = self._add_signature(final_text)

        # Preview
        logger.info("=" * 50)
        logger.info("POST PREVIEW:")
        logger.info("=" * 50)
        logger.info(final_text)
        if image:
            logger.info(f"[Image: {image}]")
        logger.info("=" * 50)

        if dry_run:
            logger.info("Dry run - not posting")
            return True

        # Post
        try:
            visibility = self.config.get("posting", {}).get("default_visibility", "PUBLIC")
            self.client.post(final_text, image_path=image, visibility=visibility)
            self._log_post(final_text, template or "none", success=True)
            logger.info("Post published successfully!")
            return True
        except Exception as e:
            logger.error(f"Failed to post: {e}")
            self._log_post(final_text, template or "none", success=False, error=str(e))
            return False

    def post_from_file(self, file_path: str, **kwargs) -> bool:
        """Post content from a text file."""
        path = Path(file_path)
        if not path.exists():
            logger.error(f"File not found: {file_path}")
            return False

        with open(path, "r", encoding="utf-8") as f:
            text = f.read().strip()

        return self.post(text, **kwargs)

    def list_templates(self):
        """List available templates."""
        templates = self.config.get("templates", {})
        logger.info("Available templates:")
        for name, template in templates.items():
            logger.info(f"  - {name}")
            logger.info(f"      Prefix: {template.get('prefix', '(none)')}")
            logger.info(f"      Suffix: {template.get('suffix', '(none)')}")

    def show_status(self):
        """Show agent status."""
        logger.info("LinkedIn Agent Status")
        logger.info("=" * 40)

        # Authentication status
        if self.client.is_authenticated():
            user = self.client.get_user_info()
            logger.info(f"Authenticated: Yes")
            logger.info(f"User: {user.get('name', 'Unknown')}")
        else:
            logger.info("Authenticated: No")

        # Config status
        logger.info(f"Config file: {self.config_path}")
        logger.info(f"Default visibility: {self.config.get('posting', {}).get('default_visibility', 'PUBLIC')}")
        logger.info(f"Hashtags: {', '.join(self.config.get('posting', {}).get('hashtags', []))}")

        # Recent posts
        log_file = self.logs_dir / f"posts_{datetime.now().strftime('%Y-%m')}.json"
        if log_file.exists():
            with open(log_file, "r", encoding="utf-8") as f:
                logs = json.load(f)
            logger.info(f"Posts this month: {len(logs)}")
            if logs:
                last = logs[-1]
                logger.info(f"Last post: {last['timestamp']}")


def main():
    parser = argparse.ArgumentParser(description="LinkedIn Auto Posting Agent")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Setup command
    subparsers.add_parser("setup", help="Setup and authenticate with LinkedIn")

    # Post command
    post_parser = subparsers.add_parser("post", help="Create a new post")
    post_parser.add_argument("text", nargs="?", help="Post text (or use --file)")
    post_parser.add_argument("--file", "-f", help="Read post content from file")
    post_parser.add_argument("--template", "-t", choices=["event_announcement", "update", "reminder"],
                            help="Apply a template")
    post_parser.add_argument("--image", "-i", help="Path to image to include")
    post_parser.add_argument("--no-hashtags", action="store_true", help="Don't add hashtags")
    post_parser.add_argument("--no-signature", action="store_true", help="Don't add signature")
    post_parser.add_argument("--dry-run", action="store_true", help="Preview without posting")

    # Templates command
    subparsers.add_parser("templates", help="List available templates")

    # Status command
    subparsers.add_parser("status", help="Show agent status")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        agent = LinkedInAgent()
    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)

    if args.command == "setup":
        success = agent.setup()
        sys.exit(0 if success else 1)

    elif args.command == "post":
        if args.file:
            success = agent.post_from_file(
                args.file,
                template=args.template,
                image=args.image,
                add_hashtags=not args.no_hashtags,
                add_signature=not args.no_signature,
                dry_run=args.dry_run
            )
        elif args.text:
            success = agent.post(
                args.text,
                template=args.template,
                image=args.image,
                add_hashtags=not args.no_hashtags,
                add_signature=not args.no_signature,
                dry_run=args.dry_run
            )
        else:
            logger.error("Provide post text or use --file")
            sys.exit(1)
        sys.exit(0 if success else 1)

    elif args.command == "templates":
        agent.list_templates()

    elif args.command == "status":
        agent.show_status()


if __name__ == "__main__":
    main()
