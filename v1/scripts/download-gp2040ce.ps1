[CmdletBinding()]
param(
    [string]$OutputDir = (Join-Path $PSScriptRoot '..\external\gp2040-ce\downloads'),
    [string]$Board = 'FlatboxRev5',
    [switch]$Passthrough,
    [switch]$List
)

$ErrorActionPreference = 'Stop'

$repo = 'OpenStickCommunity/GP2040-CE'
$api = "https://api.github.com/repos/$repo/releases/latest"

$release = Invoke-RestMethod -Uri $api
$assets = @($release.assets | Where-Object { $_.name -like '*.uf2' })

if ($List) {
    $assets |
        Sort-Object name |
        Select-Object name, browser_download_url |
        Format-Table -AutoSize
    return
}

$targetBoard = if ($Passthrough) { 'FlatboxRev5USBPassthrough' } else { $Board }
$pattern = "^GP2040-CE_.+_$([Regex]::Escape($targetBoard))\.uf2$"
$matches = @($assets | Where-Object { $_.name -match $pattern })

if ($matches.Count -ne 1) {
    Write-Host "Release: $($release.tag_name)"
    Write-Host "Pattern: $pattern"
    Write-Host "Matching assets:"
    $matches | Select-Object -ExpandProperty name
    throw "Expected exactly one matching GP2040-CE UF2 asset, found $($matches.Count). Use -List to inspect available assets."
}

$asset = $matches[0]
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$outFile = Join-Path $OutputDir $asset.name
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $outFile

$hash = Get-FileHash -Algorithm SHA256 -LiteralPath $outFile

[PSCustomObject]@{
    Release = $release.tag_name
    Asset = $asset.name
    Path = (Resolve-Path -LiteralPath $outFile).Path
    SHA256 = $hash.Hash
}
