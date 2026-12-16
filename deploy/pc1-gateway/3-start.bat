@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\common\wams.ps1" start pc1
pause
