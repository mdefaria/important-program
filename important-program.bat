@echo off
setlocal enabledelayedexpansion

echo Please enter your name:
set /p name="> "

if /i "!name!"=="Kayla" goto ShowLove
if /i "!name!"=="Micheala" goto ShowLove

echo I got a gf, bye
goto End

:ShowLove
echo.
echo        @@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo      @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo    @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo   @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo @@@@@@@@@@@@  I love you  @@@@@@@@@@@@@@@@
echo @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo   @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo    @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo      @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo        @@@@@@@@@@@@@@@@@@@@@@@@@@@@
echo          @@@@@@@@@@@@@@@@@@@@@@@@
echo            @@@@@@@@@@@@@@@@@@@@
echo              @@@@@@@@@@@@@@@@
echo                @@@@@@@@@@@@
echo                  @@@@@@@@
echo                    @@@@
echo                     @@
echo.

:End
pause