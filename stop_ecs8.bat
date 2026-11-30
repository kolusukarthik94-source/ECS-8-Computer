@echo off
powershell -NoProfile -Command "$c = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue; if ($c) { Stop-Process -Id $c.OwningProcess -Force; Write-Host 'ECS-8 stopped.' } else { Write-Host 'ECS-8 is not running.' }"
ping -n 3 127.0.0.1 >nul
