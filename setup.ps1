$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
python diagnose.py
if ($LASTEXITCODE) {exit $LASTEXITCODE}
python -c "import sys, engine, server; assert sys.version_info >= (3,12), 'Install Python 3.12 or later'"
if ($LASTEXITCODE) {exit $LASTEXITCODE}
python -m desktop --self-test
exit $LASTEXITCODE
