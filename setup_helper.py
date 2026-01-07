#!/usr/bin/env python3
"""
Signal CLI Setup Helper

Helps users detect, install, and configure Signal CLI for use with the auto-poster.

Author: DSMIL System
"""

import os
import sys
import subprocess
import shutil
import urllib.request
import zipfile
import tempfile
from pathlib import Path
from typing import Optional, List, Dict, Any


class SignalSetupHelper:
    """Helper class for Signal CLI detection, installation, and setup."""

    def __init__(self):
        self.signal_releases_url = "https://api.github.com/repos/AsamK/signal-cli/releases/latest"
        self.setup_instructions = """
Signal CLI Setup Instructions:
============================

1. Download Signal CLI from: https://github.com/AsamK/signal-cli/releases
   - Download the latest signal-cli-<version>.zip for Windows

2. Extract the ZIP file to a folder (e.g., C:\\Program Files\\signal-cli\\)

3. Add the signal-cli folder to your PATH environment variable, OR
   - Copy the path to the signal-cli.exe file
   - Put it in your config.yaml under 'signal.cli_path'

4. Register your phone number:
   signal-cli -u +1234567890 register

5. Verify the registration SMS code:
   signal-cli -u +1234567890 verify <code-from-sms>

6. Link your Signal Desktop (optional but recommended):
   signal-cli -u +1234567890 link
   - This will show a QR code that you can scan with Signal Desktop

7. Test that it's working:
   signal-cli -u +1234567890 listGroups

For detailed instructions, visit:
https://github.com/AsamK/signal-cli/wiki/Quickstart
"""

    def find_signal_cli(self) -> Optional[str]:
        """
        Search for Signal CLI executable in common Windows locations.

        Returns:
            Path to Signal CLI executable if found, None otherwise
        """
        print("🔍 Searching for Signal CLI...")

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
            # Check if in current directory's bin or lib folders
            os.path.join('bin', 'signal-cli.exe'),
            os.path.join('lib', 'signal-cli.exe'),
        ]

        # Check PATH environment variable
        path_cli = shutil.which('signal-cli')
        if path_cli:
            search_paths.append(path_cli)

        found_paths = []
        for path in search_paths:
            if path and os.path.exists(path):
                if os.access(path, os.X_OK):
                    print(f"✅ Found Signal CLI at: {path}")
                    found_paths.append(path)
                else:
                    print(f"⚠️  Found but not executable: {path}")

        if found_paths:
            return found_paths[0]  # Return first working path

        print("❌ Signal CLI not found in common locations")
        return None

    def check_signal_version(self, cli_path: str) -> Optional[str]:
        """
        Check Signal CLI version.

        Args:
            cli_path: Path to Signal CLI executable

        Returns:
            Version string if successful, None otherwise
        """
        try:
            cmd = [cli_path, '--version']
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                shell=True  # Windows compatibility
            )

            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"📋 Signal CLI version: {version}")
                return version
            else:
                print(f"⚠️  Could not get version: {result.stderr}")
                return None

        except Exception as e:
            print(f"⚠️  Error checking version: {e}")
            return None

    def check_signal_auth(self, cli_path: str, phone_number: str) -> Dict[str, Any]:
        """
        Check if Signal CLI is authenticated and get account info.

        Args:
            cli_path: Path to Signal CLI executable
            phone_number: Phone number to check

        Returns:
            Dict with auth status and account info
        """
        result = {
            'authenticated': False,
            'registered': False,
            'groups': [],
            'error': None
        }

        try:
            # Try to list groups to verify authentication
            cmd = [cli_path, '-u', phone_number, 'listGroups']
            process_result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                shell=True  # Windows compatibility
            )

            if process_result.returncode == 0:
                result['authenticated'] = True
                result['registered'] = True

                # Try to parse groups (basic check)
                try:
                    groups_output = process_result.stdout
                    if groups_output.strip():
                        result['groups'] = groups_output.strip().split('\n')
                    print(f"✅ Signal CLI authenticated for {phone_number}")
                    print(f"📋 Found {len(result['groups'])} groups/channels")
                except:
                    print(f"✅ Signal CLI authenticated for {phone_number}")
            else:
                result['error'] = process_result.stderr
                print(f"❌ Signal CLI authentication check failed: {result['error']}")

        except subprocess.TimeoutExpired:
            result['error'] = "Authentication check timed out"
            print("⏰ Authentication check timed out")
        except Exception as e:
            result['error'] = str(e)
            print(f"⚠️  Error checking authentication: {e}")

        return result

    def test_message_sending(self, cli_path: str, phone_number: str, test_group_id: Optional[str] = None) -> bool:
        """
        Test message sending capability.

        Args:
            cli_path: Path to Signal CLI executable
            phone_number: Phone number registered with Signal CLI
            test_group_id: Optional group ID to test with

        Returns:
            True if test successful, False otherwise
        """
        if not test_group_id:
            print("⚠️  No test group ID provided, skipping message test")
            return True  # Not a failure, just not testable

        try:
            test_message = "Test message from Signal Auto-Poster setup helper"
            cmd = [cli_path, '-u', phone_number, 'send', '-g', test_group_id, test_message]

            print(f"🧪 Testing message sending to group {test_group_id}...")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                shell=True  # Windows compatibility
            )

            if result.returncode == 0:
                print("✅ Test message sent successfully!")
                return True
            else:
                print(f"❌ Test message failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"⚠️  Error testing message sending: {e}")
            return False

    def download_latest_release(self, download_dir: str) -> Optional[str]:
        """
        Download the latest Signal CLI release for Windows.

        Args:
            download_dir: Directory to download to

        Returns:
            Path to downloaded ZIP file if successful, None otherwise
        """
        try:
            print("🌐 Fetching latest Signal CLI release info...")

            # This is a simplified version - in practice, you'd need to handle GitHub API
            # For now, provide manual download instructions
            print("📥 Please download Signal CLI manually from:")
            print("   https://github.com/AsamK/signal-cli/releases")
            print("   Look for: signal-cli-<version>.zip (Windows)")

            return None

        except Exception as e:
            print(f"⚠️  Error downloading release: {e}")
            return None

    def run_setup_check(self, phone_number: Optional[str] = None, test_group_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Run complete setup check and provide guidance.

        Args:
            phone_number: Phone number to check (if known)
            test_group_id: Group ID for testing (optional)

        Returns:
            Dict with setup status and recommendations
        """
        print("🚀 Signal CLI Setup Check")
        print("=" * 40)

        results = {
            'cli_found': False,
            'cli_path': None,
            'version': None,
            'authenticated': False,
            'phone_number': phone_number,
            'test_message_sent': False,
            'recommendations': []
        }

        # 1. Find Signal CLI
        cli_path = self.find_signal_cli()
        if cli_path:
            results['cli_found'] = True
            results['cli_path'] = cli_path

            # 2. Check version
            version = self.check_signal_version(cli_path)
            results['version'] = version

            # 3. Check authentication if phone number provided
            if phone_number:
                auth_result = self.check_signal_auth(cli_path, phone_number)
                results['authenticated'] = auth_result['authenticated']

                # 4. Test message sending if authenticated and test group provided
                if auth_result['authenticated'] and test_group_id:
                    test_success = self.test_message_sending(cli_path, phone_number, test_group_id)
                    results['test_message_sent'] = test_success
            else:
                results['recommendations'].append("Provide your Signal phone number to check authentication")

        else:
            results['recommendations'].append("Install Signal CLI from https://github.com/AsamK/signal-cli/releases")

        # Provide recommendations based on results
        if not results['cli_found']:
            results['recommendations'].insert(0, "CRITICAL: Signal CLI not found - installation required")

        if results['cli_found'] and not results['authenticated']:
            if phone_number:
                results['recommendations'].append("Run Signal CLI registration: signal-cli -u +1234567890 register")
                results['recommendations'].append("Then verify with SMS code: signal-cli -u +1234567890 verify <code>")
            else:
                results['recommendations'].append("Provide phone number to check authentication status")

        if results['authenticated'] and not results['test_message_sent'] and test_group_id:
            results['recommendations'].append("Verify group ID is correct and you have sending permissions")

        # Print summary
        print("\n📊 Setup Check Summary:")
        print(f"   Signal CLI Found: {'✅' if results['cli_found'] else '❌'}")
        print(f"   Authenticated: {'✅' if results['authenticated'] else '❌'}")
        print(f"   Test Message: {'✅' if results['test_message_sent'] else '❌'}")

        if results['recommendations']:
            print("\n💡 Recommendations:")
            for i, rec in enumerate(results['recommendations'], 1):
                print(f"   {i}. {rec}")

        return results

    def show_installation_guide(self):
        """Display Signal CLI installation and setup guide."""
        print(self.setup_instructions)


def main():
    """Main entry point for setup helper."""
    import argparse

    parser = argparse.ArgumentParser(description='Signal CLI Setup Helper')
    parser.add_argument(
        '--phone',
        help='Phone number to check authentication for (format: +1234567890)'
    )
    parser.add_argument(
        '--test-group',
        help='Group ID to test message sending with'
    )
    parser.add_argument(
        '--install-guide',
        action='store_true',
        help='Show installation guide'
    )

    args = parser.parse_args()

    helper = SignalSetupHelper()

    if args.install_guide:
        helper.show_installation_guide()
        return 0

    # Run setup check
    results = helper.run_setup_check(args.phone, args.test_group)

    # Exit with appropriate code
    if not results['cli_found']:
        print("\n❌ Setup incomplete - Signal CLI not found")
        return 1
    elif results['cli_found'] and not results['authenticated']:
        print("\n⚠️  Setup incomplete - Signal CLI not authenticated")
        return 1
    else:
        print("\n✅ Setup check passed!")
        return 0


if __name__ == '__main__':
    sys.exit(main())
