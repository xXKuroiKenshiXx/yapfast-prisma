# Yapfast with Prisma's look, on Windows: dresses the official Yapfast that is already installed
# (https://github.com/yapfast/yapfast/releases). It keeps updating itself from its own settings.
param([string]$App = "$env:LOCALAPPDATA\Programs\Yapfast\yapfast.exe", [string]$Data = "$env:LOCALAPPDATA\yapfast\Yapfast\data", [switch]$NoShortcuts)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $App)) { throw "Yapfast is not installed at $App" }
if (Get-Process yapfast -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $App }) {
    throw "Close Yapfast first (also from its tray icon): it would write its own settings over these"
}
New-Item -ItemType Directory -Force $Data | Out-Null
Copy-Item "$PSScriptRoot\icon\application-icon.png", "$PSScriptRoot\icon\tray-icon.png" $Data -Force
Copy-Item "$PSScriptRoot\icon\icon.ico" "$Data\prisma.ico" -Force
& $App theme install "$PSScriptRoot\theme" --data-dir $Data | Out-Host
if ($LASTEXITCODE) { throw "The theme was not installed" }

$file = "$Data\layout.json"
$layout = New-Object PSObject
if (Test-Path $file) {
    Copy-Item $file "$file.before-prisma" -Force
    $layout = [IO.File]::ReadAllText($file) | ConvertFrom-Json
}
$wanted = [IO.File]::ReadAllText("$PSScriptRoot\settings.json") | ConvertFrom-Json
foreach ($p in $wanted.PSObject.Properties) { $layout | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value -Force }
[IO.File]::WriteAllText($file, ($layout | ConvertTo-Json -Depth 100))

# Yapfast's shortcuts take the icon too.
if (-not $NoShortcuts) {
    $shell = New-Object -ComObject WScript.Shell
    $places = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs", [Environment]::GetFolderPath("Desktop"), "$env:APPDATA\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar"
    foreach ($link in Get-ChildItem $places -Filter *.lnk -Recurse -ErrorAction SilentlyContinue) {
        $shortcut = $shell.CreateShortcut($link.FullName)
        if ($shortcut.TargetPath -eq $App) { $shortcut.IconLocation = "$Data\prisma.ico"; $shortcut.Save() }
    }
}
"Yapfast is ready, with Prisma's look"
