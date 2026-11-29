@echo off
title Push AEGIS-108 to GitHub
color 0B
cls
echo ======================================================================
echo                 PUSH AEGIS-108 TO GITHUB
echo ======================================================================
echo.
echo 1. Pehle GitHub par jaakar naya repository banayein:
echo    https://github.com/new
echo    (Repository name: aegis-108)
echo.
set /p REPO_URL="Enter your GitHub Repository URL (e.g. https://github.com/Srijal001/aegis-108.git): "
if "%REPO_URL%"=="" goto error

echo.
echo [1] Linking remote origin...
git remote remove origin >nul 2>&1
git remote add origin %REPO_URL%
git branch -M main

echo.
echo [2] Pushing code to GitHub (main branch)...
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ======================================================================
    echo  [SUCCESS] Code successfully pushed to GitHub!
    echo  View your project: %REPO_URL%
    echo ======================================================================
) else (
    echo.
    echo  [FAILED] Push failed. Make sure you are signed in to GitHub.
)
goto end

:error
echo No URL entered. Aborted.

:end
pause
