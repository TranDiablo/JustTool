# PowerShell script to run Search IP Tool
Write-Host "Starting Search IP Tool..." -ForegroundColor Green

# Get the directory where this script is located
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host "Working directory: $scriptDir" -ForegroundColor Yellow

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python version: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python and add it to your PATH" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if the main script exists
if (-not (Test-Path "search_ip_tool.py")) {
    Write-Host "Error: search_ip_tool.py not found in current directory" -ForegroundColor Red
    Write-Host "Please make sure you're running this script from the correct folder" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Run the tool
Write-Host "Launching Search IP Tool..." -ForegroundColor Green
try {
    python search_ip_tool.py
} catch {
    Write-Host "Error running the tool: $_" -ForegroundColor Red
}

Write-Host "Tool finished." -ForegroundColor Green
Read-Host "Press Enter to exit" 