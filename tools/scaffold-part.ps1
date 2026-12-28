param(
    [Parameter(Mandatory = $true)]
    [string]$Category,

    [Parameter(Mandatory = $true)]
    [string]$PartId,

    [Parameter(Mandatory = $true)]
    [string]$Name,

    [ValidateSet("photo_to_3d", "cad", "procedural")]
    [string]$Preferred3DSource = "photo_to_3d",

    [int]$MinGrade = 1,

    [double]$VoltageV = 0
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$workspaceRoot = Split-Path -Parent $scriptDir
$configPath = Join-Path $workspaceRoot "config.json"
$config = Get-Content -Raw -Path $configPath | ConvertFrom-Json

$safeCategory = ($Category.Trim().ToLower() -replace '[^a-z0-9_]+', '_')
$safePartId = ($PartId.Trim().ToLower() -replace '[^a-z0-9_]+', '_')

$partDir = Join-Path (Join-Path $config.paths.components $safeCategory) $safePartId
$photosDir = Join-Path $partDir "photos"
$modelDir = Join-Path $partDir "model"
$specPath = Join-Path $partDir "spec.json"

if (Test-Path $specPath) {
    Write-Host "Component already exists at: $partDir" -ForegroundColor Yellow
    exit 1
}

New-Item -ItemType Directory -Force -Path $photosDir | Out-Null
New-Item -ItemType Directory -Force -Path $modelDir | Out-Null

$spec = [ordered]@{
    id = $safePartId
    name = $Name
    category = $safeCategory
    preferred_3d_source = $Preferred3DSource
    dimensions_mm = [ordered]@{ length = 0; width = 0; height = 0 }
    voltage_v = $VoltageV
    min_grade = $MinGrade
    safety_flags = @()
    snap_ports = @()
    notes = ""
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($specPath, ($spec | ConvertTo-Json -Depth 10), $utf8NoBom)

Write-Host "Created component: $Name" -ForegroundColor Green
Write-Host "  Drop multi-angle photos in : $photosDir"
Write-Host "  Drop 3D model (.glb/.step) : $modelDir"
Write-Host "  Edit metadata in           : $specPath"
