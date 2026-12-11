param(
    [Parameter(Mandatory = $true)]
    [string]$ExecutablePath,
    [Parameter(Mandatory = $true)]
    [string]$SourceRoot,
    [Parameter(Mandatory = $true)]
    [string]$WebRoot
)

$executable = Get-Item -LiteralPath $ExecutablePath -ErrorAction Stop
$assetsRoot = Join-Path $SourceRoot "assets"
$files = @(
    Get-ChildItem -LiteralPath $SourceRoot -File -ErrorAction Stop |
        Where-Object { $_.Extension -in @(".py", ".spec", ".txt") }
    Get-ChildItem -LiteralPath $assetsRoot -File -Recurse -ErrorAction Stop
    Get-ChildItem -LiteralPath $WebRoot -File -Recurse -ErrorAction Stop
)

$latestInput = $files | Measure-Object -Property LastWriteTimeUtc -Maximum
if ($latestInput.Maximum -gt $executable.LastWriteTimeUtc) {
    exit 1
}

exit 0
