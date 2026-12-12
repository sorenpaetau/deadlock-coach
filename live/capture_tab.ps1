# Saves full-size screenshots of Deadlock at two moments:
#   tab_*.png   while Tab is held (the scoreboard), at most one every 2 seconds
#   shop_*.png  about 0.7 s after B is pressed (the shop; B also closes it, so some frames are not the shop)
# Naive first version: polls key state (no keyboard hook) and captures the monitor the game is on.
# Nothing is captured unless Deadlock is the window in front.
# Run:  powershell -File live\capture_tab.ps1 [-Minutes 60] [-OutDir data\screens] [-NoShop] [-AnyWindow]
param(
    [int]$Minutes = 60,
    [string]$OutDir = (Join-Path $PSScriptRoot "..\data\screens"),
    [switch]$NoShop,
    [switch]$AnyWindow
)

Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text;
public static class W {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int vKey);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder s, int n);
}
"@
[W]::SetProcessDPIAware() | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
New-Item -ItemType Directory -Force $OutDir | Out-Null

$script:n = 0

function Test-KeyDown([int]$vk) { return (([W]::GetAsyncKeyState($vk) -band 0x8000) -ne 0) }

function Get-GameWindow {
    $h = [W]::GetForegroundWindow()
    $sb = New-Object System.Text.StringBuilder 256
    [W]::GetWindowText($h, $sb, 256) | Out-Null
    return @{ Handle = $h; Title = $sb.ToString() }
}

function Save-Frame([string]$prefix, $handle) {
    $b = [System.Windows.Forms.Screen]::FromHandle($handle).Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size); $g.Dispose()
    $script:n++
    $f = Join-Path $OutDir ("{0}_{1}_{2:D3}.png" -f $prefix, (Get-Date -Format "HHmmss"), $script:n)
    $bmp.Save($f, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    Write-Host "saved $f ($($b.Width)x$($b.Height))"
}

$end = (Get-Date).AddMinutes($Minutes)
$lastTab = [datetime]::MinValue; $bPrev = $false; $shopAt = $null
Write-Host "Watching Deadlock for $Minutes min: Tab held = scoreboard frame, B pressed = shop frame. Ctrl+C stops it. Saving to $OutDir"
while ((Get-Date) -lt $end) {
    Start-Sleep -Milliseconds 120

    # shop: capture once, 0.7 s after B goes down
    $bDown = Test-KeyDown 0x42
    if ($bDown -and -not $bPrev -and -not $NoShop) { $shopAt = (Get-Date).AddMilliseconds(700) }
    $bPrev = $bDown
    if ($shopAt -and (Get-Date) -ge $shopAt) {
        $shopAt = $null
        $w = Get-GameWindow
        if ($AnyWindow -or $w.Title -eq 'Deadlock') { Save-Frame "shop" $w.Handle }
    }

    # scoreboard: capture while Tab is held
    if (-not (Test-KeyDown 0x09)) { continue }
    if (((Get-Date) - $lastTab).TotalSeconds -lt 2) { continue }
    $w = Get-GameWindow
    if (-not $AnyWindow -and $w.Title -ne 'Deadlock') {
        Write-Host "Tab held, but the window in front is '$($w.Title)' - skipped"
        $lastTab = Get-Date; continue
    }
    Start-Sleep -Milliseconds 350   # let the scoreboard finish opening
    if (-not (Test-KeyDown 0x09)) { continue }
    Save-Frame "tab" $w.Handle
    $lastTab = Get-Date
}
Write-Host "Done. $($script:n) screenshot(s)."
