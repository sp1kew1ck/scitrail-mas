param(
    [Parameter(Mandatory)] [string]$RuntimeDependencies,
    [string]$PresentationSkill,
    [string]$Edge = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$output = Join-Path $root "submission"
$staging = Join-Path $root "private"
New-Item -ItemType Directory -Force -Path $staging | Out-Null

function Check-Native([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed with exit code $LASTEXITCODE" }
}

$runtimePython = Join-Path $RuntimeDependencies "python/python.exe"
$runtimeNode = Join-Path $RuntimeDependencies "node/bin/node.exe"
$env:SCITRAIL_PRESENTATION_NODE_MODULES = Join-Path $RuntimeDependencies "node/node_modules"
$env:SCITRAIL_PRESENTATION_PYTHON = $runtimePython
$env:SCITRAIL_PRESENTATION_SKILL = $PresentationSkill

& $runtimePython (Join-Path $PSScriptRoot "delivery_data.py")
Check-Native "Archive and aggregate"
& $runtimePython (Join-Path $PSScriptRoot "summarize_findings.py")
Check-Native "Audit narrative evidence"
& $runtimePython (Join-Path $PSScriptRoot "render_report.py")
Check-Native "Render report and chart"

$html = ([uri](Join-Path $output "report.html")).AbsoluteUri
$pdf = Join-Path $output "Scitrail-MAS.pdf"
$profile = Join-Path $staging "edge-final"
$edgeArgs = @("--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
              ('"--user-data-dir=' + $profile + '"'), ('"--print-to-pdf=' + $pdf + '"'), $html)
$edgeResult = Start-Process -FilePath $Edge -ArgumentList $edgeArgs -PassThru -Wait -WindowStyle Hidden
if ($edgeResult.ExitCode -or -not (Test-Path -LiteralPath $pdf)) { throw "PDF export failed." }

$deck = Join-Path $output "Scitrail-MAS.pptx"
if (Test-Path -LiteralPath $deck) {
    Move-Item -LiteralPath $deck -Destination (Join-Path $staging ("deck-" + [guid]::NewGuid() + ".pptx"))
}
& $runtimeNode (Join-Path $PSScriptRoot "build_slides.mjs")
Check-Native "Build slides"
& (Join-Path $PSScriptRoot "rehearse.ps1")
& $runtimePython (Join-Path $PSScriptRoot "verify_delivery.py")
Check-Native "Verify delivery"
