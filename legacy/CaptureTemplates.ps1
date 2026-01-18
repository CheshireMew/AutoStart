<#
.SYNOPSIS
    Captures screenshots of specified regions for PyAutoGUI matching.
#>

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$outputDir = "e:\Work\Code\AutoStart"

Write-Host "Please prepare the Antigravity UI. You have 5 seconds..."
Start-Sleep -Seconds 5

function Take-Screenshot($fileName) {
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $bitmap = New-Object System.Drawing.Bitmap($screen.Bounds.Width, $screen.Bounds.Height)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.CopyFromScreen(0, 0, 0, 0, $bitmap.Size)
    
    $path = Join-Path $outputDir $fileName
    $bitmap.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose()
    $bitmap.Dispose()
    Write-Host "Full screen captured to $path. Please CROP it to the target button manually."
}

Take-Screenshot "model_selector_full.png"
Write-Host "Captured! Now please open the model list and I will capture again in 5 seconds..."
Start-Sleep -Seconds 5
Take-Screenshot "gemini_high_full.png"

Write-Host "Done. Please use an editor to crop these two PNGs down to just the icons/text you want to match, then rename them to model_selector.png and gemini_high.png."
