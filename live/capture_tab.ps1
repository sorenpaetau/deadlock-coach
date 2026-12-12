# Saves a full-size screenshot while Tab is held in the Deadlock window.
# Naive first version: polls the Tab key (no keyboard hook), captures the monitor the game is on,
# at most one frame every 2 seconds. Nothing is captured unless Tab is down and Deadlock is in front.
# Run:  powershell -File live\capture_tab.ps1 [-Minutes 10] [-OutDir data\screens] [-AnyWindow]
param(
    [int]$Minutes = 10,
    [string]$OutDir = (Join-Path $PSScriptRoot "..\data\screens"),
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

$end = (Get-Date).AddMinutes($Minutes); $n = 0; $last = [datetime]::MinValue
Write-Host "Watching for Tab held in the Deadlock window for $Minutes min. Ctrl+C stops it. Saving to $OutDir"
while ((Get-Date) -lt $end) {
    Start-Sleep -Milliseconds 150
    if (([W]::GetAsyncKeyState(0x09) -band 0x8000) -eq 0) { continue }
    if (((Get-Date) - $last).TotalSeconds -lt 2) { continue }
    $h = [W]::GetForegroundWindow()
    $sb = New-Object System.Text.StringBuilder 256
    [W]::GetWindowText($h, $sb, 256) | Out-Null
    $title = $sb.ToString()
    if (-not $AnyWindow -and $title -ne 'Deadlock') {
        Write-Host "Tab held, but the window in front is '$title' - skipped"
        $last = Get-Date; continue
    }
    Start-Sleep -Milliseconds 350   # let the scoreboard finish opening
    if (([W]::GetAsyncKeyState(0x09) -band 0x8000) -eq 0) { continue }
    $b = [System.Windows.Forms.Screen]::FromHandle($h).Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size); $g.Dispose()
    $n++
    $f = Join-Path $OutDir ("tab_{0}_{1:D3}.png" -f (Get-Date -Format "HHmmss"), $n)
    $bmp.Save($f, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose(); $last = Get-Date
    Write-Host "saved $f ($($b.Width)x$($b.Height))"
}
Write-Host "Done. $n screenshot(s)."
