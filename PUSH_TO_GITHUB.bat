@echo off
cd /d "%~dp0"
echo.
echo === WiFi Wave Lab - GitHub push ===
echo 1) Once: create empty repo at:
echo    https://github.com/new
echo    Name: wifi-wave-lab
echo    Public, NO README, NO .gitignore
echo.
echo 2) Then this script will push.
echo.
pause

git remote remove origin 2>nul
git remote add origin https://github.com/AzCoderP/wifi-wave-lab.git
git branch -M main
git push -u origin main

if %ERRORLEVEL% NEQ 0 (
  echo.
  echo Push failed. Common fixes:
  echo  - Create the empty repo first on GitHub
  echo  - Login with AzCoderP + Personal Access Token as password
  echo  - Token: GitHub - Settings - Developer settings - Personal access tokens
  echo.
  pause
  exit /b 1
)

echo.
echo SUCCESS: https://github.com/AzCoderP/wifi-wave-lab
echo.
pause
