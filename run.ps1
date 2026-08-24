# No Wrong Door Master One-Command Startup Script
$pythonCmd = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
& $pythonCmd "$PSScriptRoot\run_all.py"
