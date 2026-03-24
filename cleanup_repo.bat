@echo off
setlocal

echo.
echo [1/5] Quitando del staging todo lo ya añadido...
git rm -r --cached .
if errorlevel 1 goto :fail

echo.
echo [2/5] Volviendo a anadir archivos respetando .gitignore...
git add .
if errorlevel 1 goto :fail

echo.
echo [3/5] Estado actual del repo:
git status

echo.
echo [4/5] Haciendo commit limpio...
git commit -m "Primer commit BetBotPro v4.7.1 limpio"
if errorlevel 1 goto :fail

echo.
echo [5/5] Listo.
echo.
echo Siguiente paso:
echo git branch -M main
echo git remote add origin TU_URL_DEL_REPO
echo git push -u origin main
pause
exit /b 0

:fail
echo.
echo Algo fallo. Revisa el mensaje de arriba.
pause
exit /b 1
