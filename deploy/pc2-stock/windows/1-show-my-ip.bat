@echo off
rem Works alone: this file can be sent without the rest of the folder.
echo.
echo   Address of this PC:
echo.
powershell -NoProfile -Command "Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway } | ForEach-Object { '     ' + $_.IPv4Address.IPAddress + '   (' + $_.InterfaceAlias + ')' }"
echo.
pause
