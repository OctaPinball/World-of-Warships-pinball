# Builds the Python environment for the machine from requirements.txt (pinned versions).
#
#   powershell -ExecutionPolicy Bypass -File tools\setup_venv.ps1                 # E:\MPF\wows\venv\mpf
#   powershell -ExecutionPolicy Bypass -File tools\setup_venv.ps1 -Venv D:\venv\mpf
#
# Needs Python 3.14 (the py launcher: `py -3.14`). An existing folder is not touched: give a new
# path, or delete the old venv first yourself.

param(
    [string]$Venv = "E:\MPF\wows\venv\mpf",
    [string]$Python = "3.14"
)
$ErrorActionPreference = "Stop"
$requirements = Join-Path $PSScriptRoot "..\requirements.txt"

if (Test-Path $Venv) {
    Write-Error "$Venv already exists. Give a new -Venv path, or delete the old venv first."
}

# 1. The venv, made by the requested Python version through the py launcher.
& py "-$Python" -m venv $Venv
if ($LASTEXITCODE -ne 0) { Write-Error "Could not create the venv with Python $Python (is it installed? try: py -0)." }
$py = Join-Path $Venv "Scripts\python.exe"

# 2. The pinned packages.
& $py -m pip install --upgrade pip
& $py -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) { Write-Error "pip install failed." }

# 3. What was installed.
& $py --version
& $py -m pip freeze
Write-Host ""
Write-Host "Done. Start the machine from the project folder with:"
Write-Host "    & `"$Venv\Scripts\Activate.ps1`"; mpf both -G `"E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe`""
