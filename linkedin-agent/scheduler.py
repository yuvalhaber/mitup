#!/usr/bin/env python3
"""
LinkedIn Post Scheduler
Schedule posts to be published at specific times.
"""

import json
import time
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
import logging
import signal
import sys

try:
    import pytz
except ImportError:
    pytz = None
    print("Warning: pytz not installed. Using UTC timezone.")

from agent import LinkedInAgent

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PostScheduler:
    """Scheduler for automated LinkedIn posting."""

    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.agent = LinkedInAgent(config_path)
        self.queue_file = Path("posts/queue.json")
        self.running = False

    def _load_config(self) -> dict:
        """Load configuration."""
        with open(self.config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _get_timezone(self):
        """Get configured timezone."""
        tz_name = self.config.get("schedule", {}).get("timezone", "UTC")
        if pytz:
            return pytz.timezone(tz_name)
        return None

    def _now(self) -> datetime:
        """Get current time in configured timezone."""
        tz = self._get_timezone()
        if tz:
            return datetime.now(tz)
        return datetime.utcnow()

    def _load_queue(self) -> list:
        """Load scheduled posts queue."""
        if self.queue_file.exists():
            with open(self.queue_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_queue(self, queue: list):
        """Save scheduled posts queue."""
        self.queue_file.parent.mkdir(exist_ok=True)
        with open(self.queue_file, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2, ensure_ascii=False)

    def schedule(
        self,
        text: str,
        scheduled_time: str,
        template: Optional[str] = None,
        image: Optional[str] = None
    ) -> dict:
        """
        Schedule a post for a specific time.

        Args:
            text: Post content
            scheduled_time: ISO format datetime string (e.g., "2024-01-15T09:00:00")
            template: Optional template name
            image: Optional image path

        Returns:
            The scheduled post entry
        """
        queue = self._load_queue()

        post_entry = {
            "id": len(queue) + 1,
            "text": text,
            "scheduled_time": scheduled_time,
            "template": template,
            "image": image,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }

        queue.append(post_entry)
        self._save_queue(queue)

        logger.info(f"Post scheduled for {scheduled_time} (ID: {post_entry['id']})")
        return post_entry

    def schedule_from_file(
        self,
        file_path: str,
        scheduled_time: str,
        **kwargs
    ) -> dict:
        """Schedule a post from a file."""
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read().strip()
        return self.schedule(text, scheduled_time, **kwargs)

    def list_scheduled(self) -> list:
        """List all scheduled posts."""
        queue = self._load_queue()
        pending = [p for p in queue if p["status"] == "pending"]

        logger.info(f"Scheduled posts: {len(pending)}")
        for post in pending:
            logger.info(f"  [{post['id']}] {post['scheduled_time']} - {post['text'][:50]}...")

        return pending

    def cancel(self, post_id: int) -> bool:
        """Cancel a scheduled post."""
        queue = self._load_queue()

        for post in queue:
            if post["id"] == post_id and post["status"] == "pending":
                post["status"] = "cancelled"
                self._save_queue(queue)
                logger.info(f"Post {post_id} cancelled")
                return True

        logger.error(f"Post {post_id} not found or already processed")
        return False

    def _process_queue(self):
        """Process scheduled posts that are due."""
        queue = self._load_queue()
        now = self._now()
        modified = False

        for post in queue:
            if post["status"] != "pending":
                continue

            scheduled = datetime.fromisoformat(post["scheduled_time"])

            # Make timezone-aware if needed
            if scheduled.tzinfo is None and now.tzinfo is not None:
                tz = self._get_timezone()
                if tz:
                    scheduled = tz.localize(scheduled)

            if scheduled <= now:
                logger.info(f"Processing scheduled post {post['id']}...")

                try:
                    success = self.agent.post(
                        post["text"],
                        template=post.get("template"),
                        image=post.get("image")
                    )
                    post["status"] = "published" if success else "failed"
                    post["processed_at"] = datetime.now().isoformat()
                except Exception as e:
                    logger.error(f"Failed to process post {post['id']}: {e}")
                    post["status"] = "failed"
                    post["error"] = str(e)

                modified = True

        if modified:
            self._save_queue(queue)

    def run(self, interval: int = 60):
        """
        Run the scheduler daemon.

        Args:
            interval: Check interval in seconds
        """
        self.running = True

        def signal_handler(sig, frame):
            logger.info("Shutting down scheduler...")
            self.running = False

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        logger.info(f"Scheduler started. Checking every {interval} seconds...")

        while self.running:
            try:
                self._process_queue()
            except Exception as e:
                logger.error(f"Error processing queue: {e}")

            # Sleep in small increments to allow quick shutdown
            for _ in range(interval):
                if not self.running:
                    break
                time.sleep(1)

        logger.info("Scheduler stopped.")

    def suggest_time(self) -> str:
        """Suggest optimal posting time based on config."""
        schedule_config = self.config.get("schedule", {})
        preferred_hours = schedule_config.get("preferred_hours", [9, 12, 17])
        preferred_days = schedule_config.get("preferred_days", ["Sunday", "Tuesday", "Thursday"])

        now = self._now()
        current_hour = now.hour

        # Find next preferred hour today
        for hour in preferred_hours:
            if hour > current_hour:
                suggested = now.replace(hour=hour, minute=0, second=0, microsecond=0)
                if suggested.strftime("%A") in preferred_days:
                    return suggested.isoformat()

        # Find next preferred day
        for days_ahead in range(1, 8):
            future = now + timedelta(days=days_ahead)
            if future.strftime("%A") in preferred_days:
                return future.replace(
                    hour=preferred_hours[0],
                    minute=0,
                    second=0,
                    microsecond=0
                ).isoformat()

        # Fallback to tomorrow at first preferred hour
        tomorrow = now + timedelta(days=1)
        return tomorrow.replace(
            hour=preferred_hours[0],
            minute=0,
            second=0,
            microsecond=0
        ).isoformat()


def main():
    parser = argparse.ArgumentParser(description="LinkedIn Post Scheduler")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Add command
    add_parser = subparsers.add_parser("add", help="Schedule a new post")
    add_parser.add_argument("text", nargs="?", help="Post text (or use --file)")
    add_parser.add_argument("--file", "-f", help="Read post from file")
    add_parser.add_argument("--time", "-t", required=True,
                           help="Scheduled time (ISO format or 'suggest')")
    add_parser.add_argument("--template", help="Template to apply")
    add_parser.add_argument("--image", "-i", help="Image path")

    # List command
    subparsers.add_parser("list", help="List scheduled posts")

    # Cancel command
    cancel_parser = subparsers.add_parser("cancel", help="Cancel a scheduled post")
    cancel_parser.add_argument("id", type=int, help="Post ID to cancel")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run the scheduler daemon")
    run_parser.add_argument("--interval", "-i", type=int, default=60,
                           help="Check interval in seconds")

    # Suggest command
    subparsers.add_parser("suggest", help="Suggest optimal posting time")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    scheduler = PostScheduler()

    if args.command == "add":
        scheduled_time = args.time
        if scheduled_time == "suggest":
            scheduled_time = scheduler.suggest_time()
            logger.info(f"Suggested time: {scheduled_time}")

        if args.file:
            scheduler.schedule_from_file(
                args.file,
                scheduled_time,
                template=args.template,
                image=args.image
            )
        elif args.text:
            scheduler.schedule(
                args.text,
                scheduled_time,
                template=args.template,
                image=args.image
            )
        else:
            logger.error("Provide post text or use --file")
            sys.exit(1)

    elif args.command == "list":
        scheduler.list_scheduled()

    elif args.command == "cancel":
        scheduler.cancel(args.id)

    elif args.command == "run":
        scheduler.run(args.interval)

    elif args.command == "suggest":
        suggested = scheduler.suggest_time()
        print(f"Suggested posting time: {suggested}")


if __name__ == "__main__":
    main()
