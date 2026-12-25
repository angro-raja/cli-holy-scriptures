$ErrorActionPreference = "Stop"
$dir = Join-Path $env:LOCALAPPDATA "holy"

# Eemalda AutoRun (kui /enabledaily oli aktiivne)
$regPath = "HKCU:\Software\Microsoft\Command Processor"
if (Test-Path $regPath) {
    $val = (Get-ItemProperty -Path $regPath -Name "AutoRun" -ErrorAction SilentlyContinue).AutoRun
    if ($val) {
        $parts = $val -split "&" | ForEach-Object { $_.Trim() } | Where-Object { $_ -and -not ($_ -match "holy\.bat.*--daily") }
        if ($parts.Count -gt 0) {
            Set-ItemProperty -Path $regPath -Name "AutoRun" -Value ($parts -join " & ")
        } else {
            Remove-ItemProperty -Path $regPath -Name "AutoRun" -ErrorAction SilentlyContinue
        }
    }
}

# Eemalda User PATH-ist
$uPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($uPath) {
    $norm = $dir.TrimEnd("\")
    $parts = $uPath.Split(";") | Where-Object { $_.Trim() -ne "" -and $_.TrimEnd("\") -ine $norm }
    [Environment]::SetEnvironmentVariable("Path", ($parts -join ";"), "User")
}

# Kustuta kaust
if (Test-Path $dir) {
    Remove-Item -Path $dir -Recurse -Force
}

Write-Output "Uninstalled cli-holy-scripture-generator (holy)."