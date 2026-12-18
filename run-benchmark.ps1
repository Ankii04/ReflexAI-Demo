Set-Location -LiteralPath $PSScriptRoot
python -m benchmarks.runner @args
exit $LASTEXITCODE
