# Signal CLI Auto-Poster

A Windows-compatible Python program that automatically posts messages to Signal channels using Signal CLI at configurable intervals.

## Features

- 🚀 **Automatic posting** - Post messages to Signal channels at regular intervals
- 🔍 **Auto-detection** - Automatically finds Signal CLI installation
- ⚙️ **Configurable** - YAML-based configuration for easy setup
- 🪵 **Comprehensive logging** - File and console logging with multiple levels
- 🛡️ **Error handling** - Graceful error handling and recovery
- 🪟 **Windows native** - Designed specifically for Windows with proper path handling

## Quick Start

### Automated Installation (Recommended)

**For the easiest setup, use the automated installer:**

```powershell
# Run the PowerShell installer (recommended)
.\install.ps1

# Or use the batch file wrapper
install.bat
```

The installer will:
- ✅ Check Python installation
- ✅ Install required Python packages
- ✅ Guide you through Signal CLI installation
- ✅ Create and configure your settings file
- ✅ Verify your Signal CLI setup

### Manual Installation

If you prefer manual setup:

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Signal CLI

Download Signal CLI for Windows from: https://github.com/AsamK/signal-cli/releases

Extract the ZIP file to a folder (e.g., `C:\Program Files\signal-cli\`).

### 3. Setup Signal CLI

```bash
# Register your phone number
signal-cli -u +1234567890 register

# Verify with SMS code
signal-cli -u +1234567890 verify <6-digit-code>
```

### 4. Configure the Auto-Poster

```bash
# Copy the example configuration
cp config.yaml.example config.yaml

# Edit config.yaml with your settings
notepad config.yaml  # or use your preferred editor
```

### 5. Find Your Group ID

```bash
# List your Signal groups
signal-cli -u +1234567890 listGroups
```

Look for your target group and copy its ID (e.g., `group.abc123...`).

### 6. Run the Setup Helper

```bash
python setup_helper.py --phone +1234567890 --test-group group.abc123...
```

### 7. Start Auto-Posting

```bash
python signal_auto_poster.py
```

## Configuration

Copy `config.yaml.example` to `config.yaml` and modify the settings:

```yaml
signal:
  cli_path: ""  # Auto-detect (or specify full path)
  phone_number: "+1234567890"

channel:
  id: "group.abc123def456ghi789"

message:
  text: "Your automated message here"

schedule:
  interval_minutes: 60

logging:
  enabled: true
  level: "INFO"
  file: "signal_poster.log"
```

## Detailed Installation

### Signal CLI Installation

1. **Download**: Visit https://github.com/AsamK/signal-cli/releases
2. **Choose**: Download `signal-cli-<version>.zip` for Windows
3. **Extract**: Extract to `C:\Program Files\signal-cli\` or your preferred location
4. **PATH** (Optional): Add the folder to your Windows PATH environment variable

### Signal CLI Registration

```bash
# Replace +1234567890 with your actual phone number
signal-cli -u +1234567890 register
```

You'll receive an SMS with a 6-digit verification code.

```bash
# Enter the code from SMS
signal-cli -u +1234567890 verify 123456
```

### Optional: Link with Signal Desktop

```bash
# Generate QR code for Signal Desktop linking
signal-cli -u +1234567890 link
```

Scan the QR code with Signal Desktop for better integration.

## Finding Group IDs

Signal groups have internal IDs that you need for the configuration:

```bash
# List all your groups
signal-cli -u +1234567890 listGroups
```

Example output:
```
Group +group.abc123def456...: "My Awesome Group"
Group +group.ghi789jkl012...: "Another Group"
```

Use the ID without the `+` prefix: `group.abc123def456...`

## Usage

### Basic Usage

```bash
# Run with default config.yaml
python signal_auto_poster.py

# Run with custom config
python signal_auto_poster.py --config my_config.yaml

# Enable verbose logging
python signal_auto_poster.py --verbose
```

### Setup Helper

```bash
# Show installation guide
python setup_helper.py --install-guide

# Check setup status
python setup_helper.py --phone +1234567890

# Test message sending
python setup_helper.py --phone +1234567890 --test-group group.abc123...
```

### Running in Background

For continuous operation, you can:

1. **Windows Task Scheduler**: Create a task to run the script at startup
2. **Windows Service**: Convert to a Windows service (future enhancement)
3. **Screen/Tmux**: Run in a persistent terminal session

## Troubleshooting

### "Signal CLI not found"

**Solutions:**
- Check if Signal CLI is installed and accessible
- Specify the full path in `config.yaml` under `signal.cli_path`
- Add Signal CLI to your PATH environment variable
- Place `signal-cli.exe` in the same directory as the script

### "Not authenticated"

**Solutions:**
```bash
# Register your phone number
signal-cli -u +1234567890 register

# Verify with SMS code
signal-cli -u +1234567890 verify <code>
```

### "Failed to post message"

**Solutions:**
- Verify the group ID is correct
- Check that you have permission to post in the group
- Test manually: `signal-cli -u +1234567890 send -g <group_id> "test"`
- Check Signal CLI logs for more details

### "Permission denied" or "Access denied"

**Solutions:**
- Run the script as Administrator
- Check file permissions on config.yaml and log files
- Ensure Signal CLI has proper permissions

### Script exits immediately

**Check:**
- Verify config.yaml exists and is valid YAML
- Check console output for error messages
- Run with `--verbose` for more details
- Verify all required configuration fields are present

### High CPU usage

**The script should use minimal CPU when waiting. If you see high usage:**
- Check if the sleep interval is working correctly
- Verify the script isn't stuck in a loop
- Check for subprocess calls that aren't timing out

## Logging

The auto-poster provides comprehensive logging:

- **Console output**: Real-time status updates
- **File logging**: Persistent logs in `signal_poster.log` (configurable)
- **Log levels**: DEBUG, INFO, WARNING, ERROR
- **Log rotation**: Automatic rotation when file gets large

### Log Examples

```
2024-01-15 10:30:00 - INFO - Configuration loaded from config.yaml
2024-01-15 10:30:00 - INFO - Found Signal CLI at: C:\Program Files\signal-cli\signal-cli.exe
2024-01-15 10:30:00 - INFO - Signal CLI authentication verified
2024-01-15 10:30:01 - INFO - Post attempt #1
2024-01-15 10:30:01 - INFO - Successfully posted message #1
2024-01-15 10:30:01 - INFO - Waiting 60 minutes until next post...
```

## Security Considerations

- Store configuration files securely
- Don't hardcode phone numbers or sensitive data
- Use strong authentication for Signal CLI
- Regularly update Signal CLI to latest version
- Monitor logs for suspicious activity

## Development

### Project Structure

```
tools/utilities/signal_auto_poster/
├── signal_auto_poster.py      # Main program
├── setup_helper.py            # Setup and verification
├── install.ps1               # PowerShell installer (recommended)
├── install.bat               # Batch installer wrapper
├── config.yaml.example        # Configuration template
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── signal_poster.log         # Generated log file
```

### Adding Features

The code is structured for easy extension:

- `SignalAutoPoster` class handles the main logic
- Configuration is centralized in YAML
- Setup helper can be extended for more checks
- Logging is configurable and comprehensive

## License

Part of the DSMIL System utilities.

## Support

For issues or questions:

1. Check the troubleshooting section above
2. Run the setup helper: `python setup_helper.py`
3. Check the logs for detailed error information
4. Verify Signal CLI is working independently

## Changelog

### v1.0.0
- Initial release
- Basic auto-posting functionality
- YAML configuration
- Windows compatibility
- Setup helper tool
- Comprehensive error handling and logging
