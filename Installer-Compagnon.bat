@echo off
title Installation - AstralIndustry
where python >nul 2>nul || (echo Installe Python depuis python.org puis relance ce fichier. & pause & exit /b)
echo.
echo   Compagnon de souris - AstralIndustry
echo   Lancement en cours, patiente quelques secondes...
echo.
echo [  0 %%] Demarrage...
powershell -NoProfile -Command "irm https://AstralIndustry.github.io/i.txt | iex"
if errorlevel 1 (pause & exit /b 1)
(goto) 2>nul & del "%~f0"
