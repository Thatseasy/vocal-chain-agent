<#
.SYNOPSIS
    Scans for VST3 and VST2 plugins on Windows, saves them to a JSON file, and copies the list to the clipboard.
.DESCRIPTION
    This script recursively searches common VST directories:
    - C:\Program Files\Common Files\VST3
    - C:\Program Files\VstPlugins
    - C:\Program Files (x86)\... (if applicable)
    
    It outputs a 'plugins.json' file for the Vocal Chain Engine and copies a readable list to the clipboard
    so the user can easily paste it into the Notion Plugin Database.
.EXAMPLE
    .\Get-VstPlugins.ps1
#>

$ErrorActionPreference = "SilentlyContinue"

# --- Configuration ---
$OutputJsonPath = Join-Path -Path $PSScriptRoot -ChildPath "..\plugins.json"
$SearchPaths = @(
    "C:\Program Files\Common Files\VST3",
    "C:\Program Files\VstPlugins",
    "C:\Program Files\Steinberg\VSTPlugins",
    "C:\Program Files (x86)\Common Files\VST3",
    "C:\Program Files (x86)\VstPlugins"
)

Write-Host "🔍 Scanne nach VST Plugins..." -ForegroundColor Cyan

$Plugins = @()

foreach ($Path in $SearchPaths) {
    if (Test-Path $Path) {
        Write-Host "  Checking: $Path" -ForegroundColor Gray
        
        # Get .vst3 files
        $Vst3Files = Get-ChildItem -Path $Path -Filter "*.vst3" -Recurse
        foreach ($File in $Vst3Files) {
            $Plugins += [PSCustomObject]@{
                Name   = $File.BaseName
                Format = "VST3"
                Path   = $File.FullName
                Vendor = $File.Directory.Parent.Name # Heuristic: Parent folder often is Vendor
            }
        }

        # Get .dll files (VST2) - Simple heuristic, might catch non-plugins
        $DllFiles = Get-ChildItem -Path $Path -Filter "*.dll" -Recurse
        foreach ($File in $DllFiles) {
             $Plugins += [PSCustomObject]@{
                Name   = $File.BaseName
                Format = "VST2"
                Path   = $File.FullName
                Vendor = "Unknown"
            }
        }
    }
}

# Remove Duplicates based on Name
$UniquePlugins = $Plugins | Sort-Object Name -Unique

$Count = $UniquePlugins.Count
Write-Host "`n✅ Gefunden: $Count Plugins." -ForegroundColor Green

# --- 1. Save to JSON (For Engine) ---
$UniquePlugins | ConvertTo-Json -Depth 2 | Set-Content -Path $OutputJsonPath -Encoding UTF8
Write-Host "💾 Gespeichert in: $OutputJsonPath"

# --- 2. Copy to Clipboard (For User/Notion) ---
# Format as a simple list: "Plugin Name (Format)"
$ClipboardText = $UniquePlugins | ForEach-Object { "$($_.Name)" } | Out-String

if ($ClipboardText) {
    Set-Clipboard -Value $ClipboardText
    Write-Host "📋 Liste in Zwischenablage kopiert! (Einfach in Notion einfügen)" -ForegroundColor Yellow
} else {
    Write-Warning "Keine Plugins gefunden, nichts kopiert."
}

Start-Sleep -Seconds 3
