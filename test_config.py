#!/usr/bin/env python3
"""
Test script for Signal Auto-Poster configuration loading and basic functionality.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from signal_auto_poster import SignalAutoPoster

def test_config_loading():
    """Test configuration loading functionality."""
    print("🧪 Testing configuration loading...")

    try:
        poster = SignalAutoPoster("test_config.yaml")

        # Test config loading
        config = poster.load_config("test_config.yaml")
        print("✅ Configuration loaded successfully")

        # Verify required fields
        required_sections = ['signal', 'channel', 'message', 'schedule']
        for section in required_sections:
            if section not in config:
                print(f"❌ Missing required section: {section}")
                return False
            print(f"✅ Found required section: {section}")

        # Verify signal section
        signal_config = config['signal']
        if 'phone_number' not in signal_config:
            print("❌ Missing phone_number in signal config")
            return False
        print(f"✅ Found phone number: {signal_config['phone_number']}")

        # Verify schedule
        schedule_config = config['schedule']
        interval = schedule_config.get('interval_minutes', 0)
        if not isinstance(interval, (int, float)) or interval <= 0:
            print("❌ Invalid interval_minutes")
            return False
        print(f"✅ Valid interval: {interval} minutes")

        print("🎉 All configuration tests passed!")
        return True

    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_signal_cli_detection():
    """Test Signal CLI detection (will fail on Linux but test the logic)."""
    print("\n🧪 Testing Signal CLI detection...")

    try:
        poster = SignalAutoPoster()

        # Load config first
        poster.config = poster.load_config("test_config.yaml")

        # Test CLI detection (will likely return None on Linux)
        cli_path = poster.find_signal_cli()

        if cli_path:
            print(f"✅ Found Signal CLI at: {cli_path}")
        else:
            print("ℹ️  Signal CLI not found (expected on Linux test environment)")

        return True

    except Exception as e:
        print(f"❌ Signal CLI detection test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Signal Auto-Poster Test Suite")
    print("=" * 40)

    tests = [
        test_config_loading,
        test_signal_cli_detection,
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        print()

    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
