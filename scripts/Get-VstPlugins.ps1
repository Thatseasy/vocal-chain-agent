$ErrorActionPreference = "SilentlyContinue"

Write-Host "🎹 Vocal Chain Agent - VST Scanner"
Write-Host "----------------------------------"

# Define Search Paths
$vst2Paths = @(
    "C:\Program Files\VSTPlugins",
    "C:\Program Files\Steinberg\VSTPlugins",
    "C:\Program Files (x86)\VSTPlugins"
)
$vst3Paths = @(
    "C:\Program Files\Common Files\VST3"
)

$plugins = @()

# Function to infer category from path
function Get-Category ($path) {
    if ($path -match "Instrument" -or $path -match "Synth") { return "Instrument" }
    if ($path -match "Effect" -or $path -match "FX") { return "Effect" }
    if ($path -match "Reverb") { return "Reverb" }
    if ($path -match "Comp") { return "Compressor" }
    if ($path -match "EQ") { return "EQ" }
    if ($path -match "Delay") { return "Delay" }
    return "Unknown"
}

# Scan VST2
foreach ($path in $vst2Paths) {
    if (Test-Path $path) {
        Write-Host "Searching VST2: $path"
        $files = Get-ChildItem -Path $path -Filter "*.dll" -Recurse
        foreach ($file in $files) {
            $plugins += [PSCustomObject]@{
                name     = $file.BaseName
                vendor   = "Unknown" # Hard to get from DLL without specific tools
                format   = "VST2"
                category = Get-Category $file.FullName
                path     = $file.FullName
            }
        }
    }
}

# Scan VST3
foreach ($path in $vst3Paths) {
    if (Test-Path $path) {
        Write-Host "Searching VST3: $path"
        $files = Get-ChildItem -Path $path -Filter "*.vst3" -Recurse
        foreach ($file in $files) {
            $plugins += [PSCustomObject]@{
                name     = $file.BaseName
                vendor   = "Unknown" # Potentially extractable from folder structure
                format   = "VST3"
                category = Get-Category $file.FullName
                path     = $file.FullName
            }
        }
    }
}

$count = $plugins.Count
Write-Host "✅ Found $count plugins."

# Export to JSON
$json = $plugins | ConvertTo-Json -Depth 3
$outputPath = Join-Path $PSScriptRoot "..\plugins.json"
$json | Set-Content -Path $outputPath -Encoding UTF8

Write-Host "💾 Saved to $outputPath"
