# Signal CLI Auto-Poster Installer for Windows
# PowerShell script to automate the installation and setup process

param(
    [string]$InstallPath = $null,
    [switch]$SkipSignalCli,
    [switch]$SkipDependencies,
    [switch]$Force
)

# Configuration
$SCRIPT_DIR = Split-Path -Parent $PSCommandPath
$DEFAULT_INSTALL_PATH = "$env:LOCALAPPDATA\SignalAutoPoster"
$SIGNAL_CLI_RELEASES_URL = "https://api.github.com/repos/AsamK/signal-cli/releases/latest"
$PYTHON_MIN_VERSION = "3.7"

# Colors for output
$GREEN = "Green"
$YELLOW = "Yellow"
$RED = "Red"
$CYAN = "Cyan"
$WHITE = "White"

function Write-ColorOutput {
    param([string]$Message, [string]$Color = $WHITE)
    Write-Host $Message -ForegroundColor $Color
}

function Write-Header {
    param([string]$Title)
    Write-Host "`n$Title" -ForegroundColor $CYAN
    Write-Host ("=" * $Title.Length) -ForegroundColor $CYAN
}

function Test-CommandExists {
    param([string]$Command)
    try {
        $null = Get-Command $Command -ErrorAction Stop
        return $true
    }
    catch {
        return $false
    }
}

function Test-PythonVersion {
    try {
        $pythonVersion = python --version 2>&1
        if ($pythonVersion -match "Python (\d+)\.(\d+)\.(\d+)") {
            $major = [int]$Matches[1]
            $minor = [int]$Matches[2]
            return ($major -gt 3) -or (($major -eq 3) -and ($minor -ge 7))
        }
    }
    catch {
        # Try python3
        try {
            $pythonVersion = python3 --version 2>&1
            if ($pythonVersion -match "Python (\d+)\.(\d+)\.(\d+)") {
                $major = [int]$Matches[1]
                $minor = [int]$Matches[2]
                return ($major -gt 3) -or (($major -eq 3) -and ($minor -ge 7))
            }
        }
        catch {
            return $false
        }
    }
    return $false
}

function Install-PythonDependencies {
    Write-Header "Installing Python Dependencies"

    if ($SkipDependencies) {
        Write-ColorOutput "Skipping Python dependencies installation as requested." $YELLOW
        return
    }

    $requirementsFile = Join-Path $SCRIPT_DIR "requirements.txt"
    if (-not (Test-Path $requirementsFile)) {
        Write-ColorOutput "Error: requirements.txt not found in $SCRIPT_DIR" $RED
        return
    }

    Write-ColorOutput "Installing required Python packages..."
    try {
        & python -m pip install --user -r $requirementsFile
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "Python dependencies installed successfully!" $GREEN
        } else {
            Write-ColorOutput "Failed to install Python dependencies. Please install manually: pip install -r requirements.txt" $RED
        }
    }
    catch {
        Write-ColorOutput "Error installing Python dependencies: $_" $RED
        Write-ColorOutput "Please install manually: pip install -r requirements.txt" $YELLOW
    }
}

function Test-SignalCli {
    Write-Header "Checking Signal CLI Installation"

    # Check common installation paths
    $signalCliPaths = @(
        "$env:LOCALAPPDATA\signal-cli\signal-cli.exe",
        "$env:PROGRAMFILES\signal-cli\signal-cli.exe",
        "$env:PROGRAMFILES(X86)\signal-cli\signal-cli.exe",
        "signal-cli.exe"
    )

    foreach ($path in $signalCliPaths) {
        if (Test-Path $path) {
            Write-ColorOutput "Found Signal CLI at: $path" $GREEN

            # Test if it works
            try {
                $version = & $path "--version" 2>&1
                Write-ColorOutput "Signal CLI version: $version" $GREEN
                return $path
            }
            catch {
                Write-ColorOutput "Signal CLI found but not working: $_" $YELLOW
            }
        }
    }

    # Check PATH
    if (Test-CommandExists "signal-cli") {
        try {
            $version = & signal-cli "--version" 2>&1
            Write-ColorOutput "Found Signal CLI in PATH: $version" $GREEN
            return "signal-cli"
        }
        catch {
            Write-ColorOutput "signal-cli command found but not working: $_" $YELLOW
        }
    }

    return $null
}

function Install-SignalCli {
    Write-Header "Signal CLI Installation"

    if ($SkipSignalCli) {
        Write-ColorOutput "Skipping Signal CLI installation as requested." $YELLOW
        return
    }

    $signalCliPath = Test-SignalCli
    if ($signalCliPath) {
        Write-ColorOutput "Signal CLI is already installed. Skipping installation." $GREEN
        return $signalCliPath
    }

    Write-ColorOutput "Signal CLI not found. Installation required." $YELLOW
    Write-ColorOutput ""
    Write-ColorOutput "Please download Signal CLI manually from:" $CYAN
    Write-ColorOutput "https://github.com/AsamK/signal-cli/releases" $CYAN
    Write-ColorOutput ""
    Write-ColorOutput "Instructions:" $WHITE
    Write-ColorOutput "1. Download the latest signal-cli-<version>.zip for Windows" $WHITE
    Write-ColorOutput "2. Extract to a folder (recommended: C:\Program Files\signal-cli\)" $WHITE
    Write-ColorOutput "3. Optionally add to PATH environment variable" $WHITE
    Write-ColorOutput ""

    $installPath = Read-Host "Enter the path where you extracted Signal CLI (or press Enter to skip)"
    if ($installPath -and (Test-Path (Join-Path $installPath "signal-cli.exe"))) {
        Write-ColorOutput "Signal CLI installation verified at: $installPath" $GREEN
        return Join-Path $installPath "signal-cli.exe"
    } else {
        Write-ColorOutput "Signal CLI installation not verified. You can configure the path in config.yaml later." $YELLOW
        return $null
    }
}

function Setup-Configuration {
    Write-Header "Configuration Setup"

    $configExample = Join-Path $SCRIPT_DIR "config.yaml.example"
    $configFile = Join-Path $SCRIPT_DIR "config.yaml"

    if (-not (Test-Path $configExample)) {
        Write-ColorOutput "Error: config.yaml.example not found" $RED
        return
    }

    if ((Test-Path $configFile) -and -not $Force) {
        Write-ColorOutput "Configuration file already exists. Use -Force to overwrite." $YELLOW
        return
    }

    Write-ColorOutput "Creating configuration file from template..."
    try {
        Copy-Item $configExample $configFile -Force
        Write-ColorOutput "Configuration file created: $configFile" $GREEN
        Write-ColorOutput ""
        Write-ColorOutput "Please edit config.yaml with your settings:" $CYAN
        Write-ColorOutput "- Signal phone number" $WHITE
        Write-ColorOutput "- Signal group/channel ID" $WHITE
        Write-ColorOutput "- Message text and interval" $WHITE
        Write-ColorOutput ""
    }
    catch {
        Write-ColorOutput "Error creating configuration file: $_" $RED
    }
}

function Run-SetupHelper {
    Write-Header "Running Setup Verification"

    $setupHelper = Join-Path $SCRIPT_DIR "setup_helper.py"

    if (-not (Test-Path $setupHelper)) {
        Write-ColorOutput "Setup helper not found. Skipping verification." $YELLOW
        return
    }

    Write-ColorOutput "Running Signal CLI setup verification..."
    Write-ColorOutput "This will check your Signal CLI installation and authentication." $CYAN
    Write-ColorOutput ""

    try {
        & python $setupHelper
    }
    catch {
        Write-ColorOutput "Error running setup helper: $_" $RED
        Write-ColorOutput "You can run it manually: python setup_helper.py" $YELLOW
    }
}

function Show-UsageInstructions {
    Write-Header "Installation Complete!"

    Write-ColorOutput "Signal CLI Auto-Poster has been installed. Here's how to use it:" $GREEN
    Write-ColorOutput ""

    Write-ColorOutput "1. Configure your settings:" $CYAN
    Write-ColorOutput "   Edit config.yaml with your Signal phone number and group ID" $WHITE
    Write-ColorOutput ""

    Write-ColorOutput "2. Register with Signal (if not done):" $CYAN
    Write-ColorOutput "   signal-cli -u +1234567890 register" $WHITE
    Write-ColorOutput "   signal-cli -u +1234567890 verify <sms-code>" $WHITE
    Write-ColorOutput ""

    Write-ColorOutput "3. Find your group ID:" $CYAN
    Write-ColorOutput "   signal-cli -u +1234567890 listGroups" $WHITE
    Write-ColorOutput ""

    Write-ColorOutput "4. Test the setup:" $CYAN
    Write-ColorOutput "   python setup_helper.py --phone +1234567890" $WHITE
    Write-ColorOutput ""

    Write-ColorOutput "5. Start auto-posting:" $CYAN
    Write-ColorOutput "   python signal_auto_poster.py" $WHITE
    Write-ColorOutput ""

    Write-ColorOutput "For more help, see README.md or run:" $CYAN
    Write-ColorOutput "python setup_helper.py --install-guide" $WHITE
}

function Main {
    Write-Header "Signal CLI Auto-Poster Installer"

    Write-ColorOutput "This script will help you install and configure the Signal CLI Auto-Poster." $WHITE
    Write-ColorOutput ""

    # Determine installation path
    if (-not $InstallPath) {
        $InstallPath = $DEFAULT_INSTALL_PATH
    }

    Write-ColorOutput "Installation path: $InstallPath" $CYAN

    # Check PowerShell execution policy
    $executionPolicy = Get-ExecutionPolicy
    if ($executionPolicy -eq "Restricted") {
        Write-ColorOutput "Warning: PowerShell execution policy is Restricted." $YELLOW
        Write-ColorOutput "You may need to run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" $YELLOW
    }

    # Check Python installation
    Write-Header "Checking Python Installation"

    if (-not (Test-CommandExists "python") -and -not (Test-CommandExists "python3")) {
        Write-ColorOutput "Error: Python is not installed or not in PATH." $RED
        Write-ColorOutput "Please install Python $PYTHON_MIN_VERSION or higher from https://python.org" $YELLOW
        exit 1
    }

    if (-not (Test-PythonVersion)) {
        Write-ColorOutput "Error: Python $PYTHON_MIN_VERSION or higher is required." $RED
        Write-ColorOutput "Please upgrade Python and try again." $YELLOW
        exit 1
    }

    Write-ColorOutput "Python installation verified." $GREEN

    # Install Python dependencies
    Install-PythonDependencies

    # Install Signal CLI
    $signalCliPath = Install-SignalCli

    # Setup configuration
    Setup-Configuration

    # Run setup verification
    if (-not $SkipSignalCli) {
        Run-SetupHelper
    }

    # Show usage instructions
    Show-UsageInstructions

    Write-Header "Installation Summary"

    Write-ColorOutput "Installation completed successfully!" $GREEN
    Write-ColorOutput ""
    Write-ColorOutput "Next steps:" $CYAN
    Write-ColorOutput "1. Edit config.yaml with your settings" $WHITE
    Write-ColorOutput "2. Run: python signal_auto_poster.py" $WHITE
    Write-ColorOutput ""
    Write-ColorOutput "For help: python setup_helper.py --install-guide" $WHITE
}

# Run the installer
try {
    Main
}
catch {
    Write-ColorOutput "Installation failed with error: $_" $RED
    Write-ColorOutput "Please check the error messages above and try again." $YELLOW
    exit 1
}
