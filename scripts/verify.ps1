[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepositoryRoot = Split-Path -Parent $PSScriptRoot
$ChecksumFile = Join-Path $RepositoryRoot "checksums.txt"

if (-not (Test-Path -LiteralPath $ChecksumFile -PathType Leaf)) {
    throw "Missing checksums.txt"
}

$Checked = 0
foreach ($Line in Get-Content -LiteralPath $ChecksumFile) {
    if ($Line -notmatch "^(?<Hash>[0-9a-fA-F]{64})  (?<Path>.+)$") {
        continue
    }

    $RelativePath = $Matches.Path -replace "/", "\"
    $File = Join-Path $RepositoryRoot $RelativePath
    if (-not (Test-Path -LiteralPath $File -PathType Leaf)) {
        throw "Missing file listed in checksums.txt: $RelativePath"
    }

    $Actual = (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash
    if ($Actual -ne $Matches.Hash) {
        throw "SHA-256 mismatch for $RelativePath"
    }
    $Checked++
}

if ($Checked -eq 0) {
    throw "No checksums were found"
}

Write-Host "Verified $Checked files."
