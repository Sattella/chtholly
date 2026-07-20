[CmdletBinding()]
param(
    [string]$Destination = (Join-Path $HOME ".codex\pets\chtholly")
)

$ErrorActionPreference = "Stop"
$RepositoryRoot = Split-Path -Parent $PSScriptRoot
$Manifest = Join-Path $RepositoryRoot "pet.json"
$Spritesheet = Join-Path $RepositoryRoot "spritesheet.webp"

if (-not (Test-Path -LiteralPath $Manifest -PathType Leaf)) {
    throw "Missing pet.json at $Manifest"
}

if (-not (Test-Path -LiteralPath $Spritesheet -PathType Leaf)) {
    throw "Missing spritesheet.webp at $Spritesheet"
}

New-Item -ItemType Directory -Path $Destination -Force | Out-Null
Copy-Item -LiteralPath $Manifest -Destination (Join-Path $Destination "pet.json") -Force
Copy-Item -LiteralPath $Spritesheet -Destination (Join-Path $Destination "spritesheet.webp") -Force

Write-Host "Installed Chtholly to $Destination"
Write-Host "Restart Codex, then select Chtholly from the pet picker."
