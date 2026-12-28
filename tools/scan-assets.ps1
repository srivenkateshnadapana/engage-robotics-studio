$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$workspaceRoot = Split-Path -Parent $scriptDir
$configPath = Join-Path $workspaceRoot "config.json"
$config = Get-Content -Raw -Encoding UTF8 -Path $configPath | ConvertFrom-Json

$dataRoot = $config.data_root
$compRoot = $config.paths.components
$prodRoot = $config.paths.products
$currPath = Join-Path $config.paths.curriculum "grades_1_to_10.json"

$imgExts = $config.photo_capture_rules.supported_image_exts
$modelExts = $config.photo_capture_rules.supported_model_exts
$minPhotos = [int]$config.photo_capture_rules.min_photos_recommended

# --- Scan Components ---
$components = @()
$componentMap = @{}

if (Test-Path $compRoot) {
    $catDirs = Get-ChildItem -Path $compRoot -Directory | Sort-Object Name
    foreach ($catDir in $catDirs) {
        $partDirs = Get-ChildItem -Path $catDir.FullName -Directory | Sort-Object Name
        foreach ($partDir in $partDirs) {
            $specPath = Join-Path $partDir.FullName "spec.json"
            $photosDir = Join-Path $partDir.FullName "photos"
            $modelDir = Join-Path $partDir.FullName "model"

            $spec = $null
            if (Test-Path $specPath) {
                $spec = Get-Content -Raw -Encoding UTF8 -Path $specPath | ConvertFrom-Json
            }

            $photos = @()
            if (Test-Path $photosDir) {
                $photos = @(Get-ChildItem -Path $photosDir -File | Where-Object { $imgExts -contains $_.Extension.ToLower() })
            }

            $models = @()
            if (Test-Path $modelDir) {
                $models = @(Get-ChildItem -Path $modelDir -File | Where-Object { $modelExts -contains $_.Extension.ToLower() })
            }

            $preferred = if ($spec -and $spec.preferred_3d_source) { $spec.preferred_3d_source } else { "photo_to_3d" }
            $status = "needs_assets"
            if ($models.Count -gt 0) {
                $status = "model_ready"
            } elseif ($preferred -eq "procedural") {
                $status = "procedural_ready"
            } elseif ($preferred -eq "cad") {
                $status = "needs_cad"
            } elseif ($photos.Count -ge $minPhotos) {
                $status = "ready_for_photo3d"
            } elseif ($photos.Count -gt 0) {
                $status = "needs_more_photos"
            }

            $id = if ($spec -and $spec.id) { $spec.id } else { $partDir.Name }
            $entry = [ordered]@{
                id = $id
                name = if ($spec -and $spec.name) { $spec.name } else { $partDir.Name }
                category = $catDir.Name
                preferred_3d_source = $preferred
                photo_count = $photos.Count
                model_count = $models.Count
                model_files = @($models | ForEach-Object { $_.Name })
                snap_port_count = if ($spec -and $spec.snap_ports) { @($spec.snap_ports).Count } else { 0 }
                min_grade = if ($spec -and $spec.min_grade) { $spec.min_grade } else { 1 }
                safety_flags = if ($spec -and $spec.safety_flags) { @($spec.safety_flags) } else { @() }
                notes = if ($spec -and $spec.notes) { $spec.notes } else { "" }
                status = $status
                path = $partDir.FullName
            }
            $components += $entry
            $componentMap[$id] = $entry
        }
    }
}

# --- Scan Products ---
$products = @()
if (Test-Path $prodRoot) {
    $pCatDirs = Get-ChildItem -Path $prodRoot -Directory | Sort-Object Name
    foreach ($pCatDir in $pCatDirs) {
        $prodDirs = Get-ChildItem -Path $pCatDir.FullName -Directory | Sort-Object Name
        foreach ($prodDir in $prodDirs) {
            $prodJsonPath = Join-Path $prodDir.FullName "product.json"
            $asmJsonPath = Join-Path $prodDir.FullName "assembly.json"
            $refDir = Join-Path $prodDir.FullName "reference_photos"
            $renDir = Join-Path $prodDir.FullName "renders"

            $prod = if (Test-Path $prodJsonPath) { Get-Content -Raw -Encoding UTF8 -Path $prodJsonPath | ConvertFrom-Json } else { $null }
            $asm = if (Test-Path $asmJsonPath) { Get-Content -Raw -Encoding UTF8 -Path $asmJsonPath | ConvertFrom-Json } else { $null }
            $refCount = if (Test-Path $refDir) { @(Get-ChildItem -Path $refDir -File | Where-Object { $imgExts -contains $_.Extension.ToLower() }).Count } else { 0 }
            $renCount = if (Test-Path $renDir) { @(Get-ChildItem -Path $renDir -File | Where-Object { $imgExts -contains $_.Extension.ToLower() }).Count } else { 0 }

            $bomMissing = @()
            $bomReady = 0
            $bomTotal = 0
            if ($prod -and $prod.bom) {
                foreach ($b in $prod.bom) {
                    $bomTotal++
                    if (-not $componentMap.ContainsKey($b.component_id)) {
                        $bomMissing += $b.component_id
                    } else {
                        $st = $componentMap[$b.component_id].status
                        if ($st -eq "model_ready" -or $st -eq "procedural_ready") {
                            $bomReady++
                        }
                    }
                }
            }

            $products += [ordered]@{
                id = if ($prod -and $prod.id) { $prod.id } else { $prodDir.Name }
                name = if ($prod -and $prod.name) { $prod.name } else { $prodDir.Name }
                category = $pCatDir.Name
                difficulty = if ($prod -and $prod.difficulty) { $prod.difficulty } else { "unspecified" }
                recommended_grades = if ($prod -and $prod.recommended_grades) { @($prod.recommended_grades) } else { @() }
                estimated_time_minutes = if ($prod -and $prod.estimated_time_minutes) { $prod.estimated_time_minutes } else { 0 }
                bom_total = $bomTotal
                bom_models_ready = $bomReady
                bom_missing = $bomMissing
                reference_photo_count = $refCount
                render_count = $renCount
                step_count = if ($asm -and $asm.steps) { @($asm.steps).Count } else { 0 }
                assembly_status = if ($asm -and $asm.status) { $asm.status } else { "missing" }
                path = $prodDir.FullName
            }
        }
    }
}

# --- Read Curriculum ---
$curriculum = if (Test-Path $currPath) { Get-Content -Raw -Encoding UTF8 -Path $currPath | ConvertFrom-Json } else { $null }

# --- Build Summary ---
$summary = [ordered]@{
    generated_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    data_root = $dataRoot
    component_count = $components.Count
    model_ready_count = @($components | Where-Object { $_.status -eq "model_ready" -or $_.status -eq "procedural_ready" }).Count
    ready_for_photo3d_count = @($components | Where-Object { $_.status -eq "ready_for_photo3d" }).Count
    needs_cad_count = @($components | Where-Object { $_.status -eq "needs_cad" }).Count
    needs_photos_count = @($components | Where-Object { $_.status -eq "needs_more_photos" -or $_.status -eq "needs_assets" }).Count
    product_count = $products.Count
    category_count = @($components | ForEach-Object { $_.category } | Sort-Object -Unique).Count
}

$catalog = [ordered]@{
    summary = $summary
    providers = $config.providers
    components = $components
    products = $products
    curriculum = $curriculum
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$jsonText = $catalog | ConvertTo-Json -Depth 12

$indexJsonPath = Join-Path $dataRoot "catalog_index.json"
$indexJsPath = Join-Path $workspaceRoot "catalog_index.js"

[System.IO.File]::WriteAllText($indexJsonPath, $jsonText, $utf8NoBom)
[System.IO.File]::WriteAllText($indexJsPath, ("window.ROBOTICS_CATALOG = " + $jsonText + ";"), $utf8NoBom)

Write-Host "Scan complete!" -ForegroundColor Green
Write-Host "  Components       : $($summary.component_count) ($($summary.model_ready_count) 3D-ready, $($summary.ready_for_photo3d_count) queued for Photo->3D, $($summary.needs_cad_count) awaiting CAD)"
Write-Host "  Products         : $($summary.product_count)"
Write-Host "  JSON Index       : $indexJsonPath"
Write-Host "  Dashboard Feed   : $indexJsPath"
