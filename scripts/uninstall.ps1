[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = "High")]
param(
    [string]$Destination = (Join-Path $HOME ".codex\pets\chtholly")
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $Destination)) {
    Write-Host "Chtholly is not installed at $Destination"
    return
}

if ($PSCmdlet.ShouldProcess($Destination, "Remove the Chtholly Codex pet")) {
    Remove-Item -LiteralPath $Destination -Recurse -Force
    Write-Host "Removed Chtholly from $Destination"
}
