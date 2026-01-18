<#
.SYNOPSIS
    Antigravity Auto-Start Script (Stable Keyboard Version)
    
.DESCRIPTION
    1. Start Antigravity
    2. Wait for app readiness (60s)
    3. Use Keyboard Shortcuts (Command Palette) for guaranteed stability:
       - Ctrl+Shift+P -> "Select Model" -> Choose Gemini
       - Ctrl+L -> Type greeting
#>

Add-Type -AssemblyName System.Windows.Forms

$antigravityPath = "D:\Software\Code\Antigravity\Antigravity.exe"
$greeting = "Good morning"
$maxWaitSeconds = 60 # Faster timeout as requested

# Initialize Shell
$wshell = New-Object -ComObject WScript.Shell

# 1. Start Software
$process = Get-Process "Antigravity" -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $antigravityPath }
if (-not $process) {
    Write-Host "Starting Antigravity..."
    Start-Process $antigravityPath
    Start-Sleep -Seconds 20 # Wait for initial splash/loading
}
else {
    Write-Host "Antigravity is already running."
}

# 2. Wait for and Activate Window
$elapsed = 0
$windowFound = $false
Write-Host "Waiting for Antigravity window..."
while ($elapsed -lt $maxWaitSeconds -and -not $windowFound) {
    if ($wshell.AppActivate("Antigravity")) {
        $windowFound = $true
        Write-Host "Antigravity window activated."
    }
    else {
        Start-Sleep -Seconds 2
        $elapsed += 2
    }
}

if (-not $windowFound) {
    Write-Error "Could not activate Antigravity window."
    exit
}

Start-Sleep -Seconds 5 # Final buffer for UI fragments to load

# 3. Select Model using Command Palette (Most Stable Method)
Write-Host "Selecting model via Command Palette..."
$wshell.SendKeys("^+p") # Ctrl+Shift+P
Start-Sleep -Milliseconds 800
$wshell.SendKeys("Select Model") # Search for model selection command
Start-Sleep -Milliseconds 500
$wshell.SendKeys("{ENTER}")
Start-Sleep -Milliseconds 800
$wshell.SendKeys("Gemini 3 Pro (High)") # Type model name
Start-Sleep -Milliseconds 500
$wshell.SendKeys("{ENTER}")
Write-Host "Model selection command sent."

Start-Sleep -Seconds 1

# 4. Focus Chat and Send Greeting
Write-Host "Focusing chat input (Ctrl+L)..."
$wshell.SendKeys("^l") # Ctrl+L to focus chat
Start-Sleep -Milliseconds 800

# Clear any existing text if necessary (optional)
# $wshell.SendKeys("^a{BACKSPACE}") 

Write-Host "Sending greeting..."
# We send keys slower or in one go
$wshell.SendKeys($greeting)
Start-Sleep -Milliseconds 500
$wshell.SendKeys("{ENTER}")

Write-Host "Done! Automation sequence completed."
