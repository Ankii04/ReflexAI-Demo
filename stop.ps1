$ErrorActionPreference = "Stop"
$base = "http://127.0.0.1:8765"
$home = Invoke-WebRequest -UseBasicParsing -Uri "$base/" -SessionVariable labSession
if ($home.Content -notmatch "ReflexAI") {throw "Unexpected local server"}
Invoke-RestMethod -Uri "$base/api/shutdown" -Method Post -ContentType "application/json" -Body "{}" -WebSession $labSession
