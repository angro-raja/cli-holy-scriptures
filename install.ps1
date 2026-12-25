$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$raw = "https://raw.githubusercontent.com/angro-raja/cli-holy-scripture-generator/main"
$dir = Join-Path $env:LOCALAPPDATA "holy"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
foreach ($f in @("holy.py", "holy.bat")) {
    Invoke-WebRequest -Uri "$raw/$f" -OutFile (Join-Path $dir $f) -UseBasicParsing
}
$uPath = [Environment]::GetEnvironmentVariable("Path", "User")
$parts = @(); if ($uPath) { $parts = $uPath.Split(";") | Where-Object { $_.Trim() -ne "" } }
$norm = $dir.TrimEnd("\")
if (-not ($parts | Where-Object { $_.TrimEnd("\") -ieq $norm })) {
    [Environment]::SetEnvironmentVariable("Path", (($parts + $dir) -join ";"), "User")
}
if (-not (($env:Path -split ";") | Where-Object { $_.TrimEnd("\") -ieq $norm })) {
    $env:Path = "$env:Path;$dir"
}
Write-Output "Installed to $dir"
Write-Output "Open a new terminal and run: holy"