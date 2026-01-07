#!/usr/bin/env python3
"""
Signal CLI Auto-Poster

A Windows-compatible Python program that automatically posts messages to Signal channels
using Signal CLI at configurable intervals.

Author: DSMIL System
"""

import os
import sys
import time
import signal
import logging
import subprocess
import yaml
from pathlib import Path
from typing import Optional, Dict, Any


class SignalAutoPoster:
    """Main class for Signal CLI Auto-Poster functionality."""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = {}
        self.signal_cli_path = None
        self.running = False
        self.setup_logging()

    def setup_logging(self):
        """Setup logging configuration."""
        # Create logger
        self.logger = logging.getLogger('signal_poster')
        self.logger.setLevel(logging.INFO)

        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)

        # Add handler to logger
        self.logger.addHandler(console_handler)

    def load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Load and validate YAML configuration.

        Args:
            config_path: Path to the YAML configuration file

        Returns:
            Dict containing configuration values

        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML parsing fails
            ValueError: If configuration is invalid
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML configuration: {e}")

        # Validate required fields
        required_fields = ['signal', 'channel', 'message', 'schedule']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required configuration section: {field}")

        # Validate signal section
        signal_config = config['signal']
        if 'phone_number' not in signal_config:
            raise ValueError("Missing signal.phone_number in configuration")

        # Validate channel section
        channel_config = config['channel']
        if 'id' not in channel_config:
            raise ValueError("Missing channel.id in configuration")

        # Validate message section
        message_config = config['message']
        if 'text' not in message_config:
            raise ValueError("Missing message.text in configuration")

        # Validate schedule section
        schedule_config = config['schedule']
        if 'interval_minutes' not in schedule_config:
            raise ValueError("Missing schedule.interval_minutes in configuration")

        interval = schedule_config['interval_minutes']
        if not isinstance(interval, (int, float)) or interval <= 0:
            raise ValueError("schedule.interval_minutes must be a positive number")

        self.logger.info(f"Configuration loaded from {config_path}")
        return config

    def find_signal_cli(self) -> Optional[str]:
        """
        Search for Signal CLI executable in common Windows locations.

        Returns:
            Path to Signal CLI executable if found, None otherwise
        """
        # Check explicit path from config first
        if self.config.get('signal', {}).get('cli_path'):
            cli_path = self.config['signal']['cli_path']
            if os.path.exists(cli_path) and os.access(cli_path, os.X_OK):
                self.logger.info(f"Found Signal CLI at configured path: {cli_path}")
                return cli_path

        # Common Windows installation paths
        search_paths = [
            # Local AppData (common installation location)
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'signal-cli', 'signal-cli.exe'),
            # Program Files
            os.path.join(os.environ.get('PROGRAMFILES', ''), 'signal-cli', 'signal-cli.exe'),
            # Program Files (x86)
            os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'signal-cli', 'signal-cli.exe'),
            # Current directory
            'signal-cli.exe',
            'signal-cli.bat',
        ]

        # Check PATH environment variable
        import shutil
        path_cli = shutil.which('signal-cli')
        if path_cli:
            search_paths.append(path_cli)

        for path in search_paths:
            if path and os.path.exists(path) and os.access(path, os.X_OK):
                self.logger.info(f"Found Signal CLI at: {path}")
                return path

        self.logger.warning("Signal CLI not found in common locations")
        return None

    def check_signal_auth(self, cli_path: str, phone_number: str) -> bool:
        """
        Check if Signal CLI is authenticated and can list groups.

        Args:
            cli_path: Path to Signal CLI executable
            phone_number: Phone number registered with Signal CLI

        Returns:
            True if authenticated, False otherwise
        """
        try:
            # Try to list groups to verify authentication
            cmd = [cli_path, '-u', phone_number, 'listGroups']
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                shell=True  # Windows compatibility
            )

            if result.returncode == 0:
                self.logger.info("Signal CLI authentication verified")
                return True
            else:
                self.logger.warning("Signal CLI authentication check failed")
                self.logger.debug(f"Command output: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error("Signal CLI authentication check timed out")
            return False
        except Exception as e:
            self.logger.error(f"Error checking Signal CLI authentication: {e}")
            return False

    def post_message(self, cli_path: str, phone_number: str, channel_id: str, message: str) -> bool:
        """
        Post a message to a Signal channel using Signal CLI.

        Args:
            cli_path: Path to Signal CLI executable
            phone_number: Phone number registered with Signal CLI
            channel_id: Signal group/channel ID
            message: Message text to send

        Returns:
            True if message was sent successfully, False otherwise
        """
        try:
            # Signal CLI send command for groups
            cmd = [cli_path, '-u', phone_number, 'send', '-g', channel_id, message]

            self.logger.info(f"Posting message to channel {channel_id}")
            self.logger.debug(f"Command: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                shell=True  # Windows compatibility
            )

            if result.returncode == 0:
                self.logger.info("Message posted successfully")
                return True
            else:
                self.logger.error(f"Failed to post message (exit code {result.returncode})")
                if result.stderr:
                    self.logger.error(f"Signal CLI error: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error("Message posting timed out")
            return False
        except Exception as e:
            self.logger.error(f"Error posting message: {e}")
            return False

    def setup_file_logging(self, log_file: str, log_level: str = "INFO"):
        """Setup file logging in addition to console logging."""
        try:
            # Create file handler
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))

            # Use same formatter as console
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)

            # Add file handler to logger
            self.logger.addHandler(file_handler)
            self.logger.info(f"File logging enabled: {log_file}")

        except Exception as e:
            self.logger.error(f"Failed to setup file logging: {e}")

    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        self.logger.info("Received shutdown signal, stopping...")
        self.running = False

    def run(self):
        """Main execution loop."""
        try:
            # Load configuration
            self.config = self.load_config(self.config_path)

            # Setup file logging if configured
            if self.config.get('logging', {}).get('enabled', False):
                log_file = self.config['logging'].get('file', 'signal_poster.log')
                log_level = self.config['logging'].get('level', 'INFO')
                self.setup_file_logging(log_file, log_level)

            # Find Signal CLI
            cli_path = self.find_signal_cli()
            if not cli_path:
                self.logger.error("Signal CLI not found. Please install Signal CLI and try again.")
                self.logger.error("Download from: https://github.com/AsamK/signal-cli")
                return 1

            # Check authentication
            phone_number = self.config['signal']['phone_number']
            if not self.check_signal_auth(cli_path, phone_number):
                self.logger.error("Signal CLI is not authenticated.")
                self.logger.error("Please run 'signal-cli link' to authenticate your device.")
                return 1

            # Get configuration values
            channel_id = self.config['channel']['id']
            message = self.config['message']['text']
            interval_minutes = self.config['schedule']['interval_minutes']

            self.logger.info(f"Starting auto-poster for channel: {channel_id}")
            self.logger.info(f"Interval: {interval_minutes} minutes")
            self.logger.info(f"Message: {message}")

            # Setup signal handler for graceful shutdown
            signal.signal(signal.SIGINT, self.signal_handler)
            signal.signal(signal.SIGTERM, self.signal_handler)

            self.running = True
            post_count = 0

            while self.running:
                post_count += 1
                self.logger.info(f"Post attempt #{post_count}")

                # Post the message
                success = self.post_message(cli_path, phone_number, channel_id, message)

                if success:
                    self.logger.info(f"Successfully posted message #{post_count}")
                else:
                    self.logger.error(f"Failed to post message #{post_count}")

                # Wait for next interval (unless this is the last iteration)
                if self.running:
                    self.logger.info(f"Waiting {interval_minutes} minutes until next post...")
                    time.sleep(interval_minutes * 60)

            self.logger.info("Auto-poster stopped gracefully")
            return 0

        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
            return 0
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            return 1


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Signal CLI Auto-Poster')
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Create and run the auto-poster
    poster = SignalAutoPoster(args.config)

    if args.verbose:
        poster.logger.setLevel(logging.DEBUG)
        for handler in poster.logger.handlers:
            handler.setLevel(logging.DEBUG)

    return poster.run()


if __name__ == '__main__':
    sys.exit(main())
