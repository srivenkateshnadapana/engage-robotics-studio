param([int]$Port = 8765)

$workspaceRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$pyExe = "C:\Users\WELCOME\AppData\Local\Programs\Python\Python312\python.exe"
if (-not (Test-Path $pyExe)) { $pyExe = "python" }

Write-Host "Starting ENGAGE Robotics Studio Server on http://127.0.0.1:$Port/dashboard.html" -ForegroundColor Cyan
& $pyExe "$workspaceRoot\tools\studio_server.py" $Port
