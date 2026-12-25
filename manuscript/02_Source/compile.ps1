[CmdletBinding()]
param (
    [switch]$Main,
    [switch]$Supplementary,
    [switch]$All,
    [switch]$Clean
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

$runMain = $Main -or $All
$runSuppl = $Supplementary -or $All

if (-not $Main -and -not $Supplementary -and -not $All -and -not $Clean) {
    $runMain = $true
    $runSuppl = $true
}

if ($Clean) {
    Write-Host "Cleaning up LaTeX build files..." -ForegroundColor Cyan
    $extensions = @("*.aux", "*.bbl", "*.blg", "*.log", "*.fls", "*.fdb_latexmk", "*.synctex.gz", "*.toc", "*.out")
    foreach ($ext in $extensions) {
        Remove-Item -Path "$ScriptDir\$ext" -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Clean complete." -ForegroundColor Green
    exit 0
}

Write-Host "Starting LaTeX compilation workflow..." -ForegroundColor Cyan
$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

$FinalsDir = Join-Path (Split-Path -Parent $ScriptDir) "01_Finals"
$BibDir = Join-Path (Split-Path -Parent $ScriptDir) "04_Bibliography_and_Audits"
if (-not (Test-Path $FinalsDir)) { New-Item -ItemType Directory -Path $FinalsDir -Force | Out-Null }

$env:TEXINPUTS = ".;$ScriptDir//;"
$env:BIBINPUTS = ".;$ScriptDir//;$BibDir//;"

Push-Location $ScriptDir

function Invoke-CheckedCommand {
    param (
        [string]$Program,
        [string[]]$Arguments,
        [switch]$AllowFailure
    )

    & $Program @Arguments
    if ($LASTEXITCODE -ne 0 -and -not $AllowFailure) {
        throw "$Program failed with exit code $LASTEXITCODE."
    }
}

function Compile-Main {
    Write-Host "`n=== Compiling Main Manuscript (main.tex) ===" -ForegroundColor Green

    Write-Host "Pass 1/3: Running pdflatex..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "main.tex") -AllowFailure

    Write-Host "Pass 2/3: Running bibtex..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "bibtex" -Arguments @("main") -AllowFailure

    Write-Host "Pass 3/3: Re-running pdflatex (cross-references)..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "main.tex") -AllowFailure
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "main.tex") -AllowFailure

    if (Test-Path "main.pdf") {
        Move-Item -Path "main.pdf" -Destination (Join-Path $FinalsDir "main.pdf") -Force
        Write-Host "Compilation successful: published to ..\01_Finals\main.pdf" -ForegroundColor Green
    } else {
        throw "Compilation completed but main.pdf was not found."
    }
}

function Compile-Supplementary {
    Write-Host "`n=== Compiling Supplementary Information (supporting_information.tex) ===" -ForegroundColor Green

    Write-Host "Pass 1/3: Running pdflatex..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "supporting_information.tex") -AllowFailure

    Write-Host "Pass 2/3: Running bibtex..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "bibtex" -Arguments @("supporting_information") -AllowFailure

    Write-Host "Pass 3/3: Re-running pdflatex (cross-references)..." -ForegroundColor Yellow
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "supporting_information.tex") -AllowFailure
    Invoke-CheckedCommand -Program "pdflatex" -Arguments @("-interaction=nonstopmode", "supporting_information.tex") -AllowFailure

    if (Test-Path "supporting_information.pdf") {
        Move-Item -Path "supporting_information.pdf" -Destination (Join-Path $FinalsDir "supporting_information.pdf") -Force
        Write-Host "Compilation successful: published to ..\01_Finals\supporting_information.pdf" -ForegroundColor Green
    } else {
        throw "Compilation completed but supporting_information.pdf was not found."
    }
}

try {
    if ($runMain) {
        Compile-Main
    }

    if ($runSuppl) {
        Compile-Supplementary
    }

    $Elapsed = [Math]::Round($Stopwatch.Elapsed.TotalSeconds, 1)
    Write-Host "`nAll build operations completed successfully in $Elapsed seconds." -ForegroundColor Green

    # Automatically clean intermediate files
    Write-Host "Cleaning intermediate build files..." -ForegroundColor Cyan
    $extensions = @("*.aux", "*.bbl", "*.blg", "*.log", "*.fls", "*.fdb_latexmk", "*.synctex.gz", "*.toc", "*.out")
    foreach ($ext in $extensions) {
        Remove-Item -Path "$ScriptDir\$ext" -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Clean complete." -ForegroundColor Green
}
catch {
    Write-Host "`nERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check log files for details." -ForegroundColor Red
    exit 1
}
finally {
    Pop-Location
}

