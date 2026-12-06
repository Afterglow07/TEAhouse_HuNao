@echo off
cd /d "%~dp0"
set "TEAHOUSE_NODE=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe"
echo Open http://127.0.0.1:5180 in your browser.
"%TEAHOUSE_NODE%" server.cjs
pause
