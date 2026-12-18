Set-Location -LiteralPath $PSScriptRoot
python -m unittest discover -v
exit $LASTEXITCODE
