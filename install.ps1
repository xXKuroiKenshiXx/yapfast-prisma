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
$ErrorActionPreference = "Continue"
$said = (& $App theme install "$PSScriptRoot" --data-dir $Data 2>&1 | Out-String)
$ErrorActionPreference = "Stop"
# Installed before from another copy of this folder: Yapfast keeps that one.
if ($LASTEXITCODE -and $said -notmatch "already uses") { throw "The theme was not installed: $said" }

$file = "$Data\layout.json"
$layout = New-Object PSObject
if (Test-Path $file) {
    Copy-Item $file "$file.before-prisma" -Force
    $layout = [IO.File]::ReadAllText($file) | ConvertFrom-Json
}
$wanted = [IO.File]::ReadAllText("$PSScriptRoot\settings.json") | ConvertFrom-Json
# The sounds chosen for other themes stay.
if ($layout.theme_sounds) { foreach ($p in $layout.theme_sounds.PSObject.Properties) { if (-not $wanted.theme_sounds.($p.Name)) { $wanted.theme_sounds | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value } } }
foreach ($p in $wanted.PSObject.Properties) { $layout | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value -Force }
[IO.File]::WriteAllText($file, ($layout | ConvertTo-Json -Depth 100))

# The plugin, the way Yapfast files one itself (crates/yapfast-plugins/src/store.rs).
function Get-Sha([byte[]]$Bytes) { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($Bytes) | ForEach-Object { $_.ToString("x2") }) }
$id = "io.github.xxkuroikenshixx.columnas"
$code = [IO.File]::ReadAllBytes("$PSScriptRoot\plugin.js")
$manifest = [IO.File]::ReadAllBytes("$PSScriptRoot\yapfast-plugin.json")
$script = Get-Sha $code
$address = Get-Sha ([Text.Encoding]::ASCII.GetBytes("${script}:$(Get-Sha $manifest)"))
New-Item -ItemType Directory -Force "$Data\plugins\store\$address" | Out-Null
[IO.File]::WriteAllBytes("$Data\plugins\store\$address\plugin.js", $code)
[IO.File]::WriteAllBytes("$Data\plugins\store\$address\manifest.json", $manifest)
$lockFile = "$Data\plugins\lock.json"
$lock = '{"version":1,"plugins":{}}' | ConvertFrom-Json
if (Test-Path $lockFile) { $lock = [IO.File]::ReadAllText($lockFile) | ConvertFrom-Json }
$old = $lock.plugins.$id
$entry = [ordered]@{ source = "https://github.com/xXKuroiKenshiXx/yapfast-prisma"; path = ""; ref = "main"; rev = $script.Substring(0, 40)
    origin = "url"; store = $address; script_sha256 = $script; manifest_sha256 = (Get-Sha $manifest); enabled = $(if ($old) { $old.enabled } else { $true }) }
$lock.plugins | Add-Member -NotePropertyName $id -NotePropertyValue $entry -Force
[IO.File]::WriteAllText($lockFile, ($lock | ConvertTo-Json -Depth 100))
if ($old -and $old.store -match '^[0-9a-f]{64}$' -and $old.store -ne $address) { Remove-Item -Recurse -Force "$Data\plugins\store\$($old.store)" -ErrorAction SilentlyContinue }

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
