[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$Directory
)

if ([string]::IsNullOrWhiteSpace($Directory)) {
    [Console]::Error.WriteLine('Usage: .\generate-batch.ps1 DIRECTORY')
    exit 2
}

try {
    if (-not (Test-Path -LiteralPath $Directory -PathType Container -ErrorAction Stop)) {
        throw 'Expected an existing directory.'
    }
    $files = @(Get-ChildItem -LiteralPath $Directory -File -Force -ErrorAction Stop |
        Where-Object { $_.Extension -eq '.txt' } |
        Sort-Object -Property Name)
}
catch {
    [Console]::Error.WriteLine("Cannot open input directory '$Directory'. $($_.Exception.Message)")
    exit 2
}

if ($files.Count -eq 0) {
    [Console]::Error.WriteLine("No .txt files found in $Directory")
    exit 2
}

$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    [Console]::Error.WriteLine('Project Python was not found. Follow the Windows setup in README.md.')
    exit 2
}

$succeeded = 0
$failed = 0
$PSNativeCommandUseErrorActionPreference = $false
Push-Location -LiteralPath $PSScriptRoot -ErrorAction Stop
try {
    foreach ($file in $files) {
        Write-Host "`nProcessing $($file.Name)"
        $timer = [System.Diagnostics.Stopwatch]::StartNew()
        & $python -u generate.py -- $file.FullName
        $status = $LASTEXITCODE
        $timer.Stop()
        $elapsed = $timer.Elapsed.TotalSeconds.ToString('0.00', [Globalization.CultureInfo]::InvariantCulture)

        if ($status -eq 0) {
            Write-Host "Done! $($file.Name) took $elapsed seconds to generate its WAV."
            $succeeded++
        }
        else {
            [Console]::Error.WriteLine("Failed: $($file.Name) after $elapsed seconds (Python exit $status).")
            $failed++
        }
    }
}
finally {
    Pop-Location
}

Write-Host "`nBatch complete. $succeeded succeeded, $failed failed."
if ($failed -gt 0) {
    exit 1
}
exit 0
