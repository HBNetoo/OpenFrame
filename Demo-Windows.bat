@echo off
setlocal
cd /d "%~dp0"
set "BL=blender.exe"
where blender.exe >nul 2>&1
if errorlevel 1 (
  set "BL="
  for /d %%B in ("%ProgramFiles%\Blender Foundation\Blender *") do if exist "%%~fB\blender.exe" set "BL=%%~fB\blender.exe"
  if exist "%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe" set "BL=%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe"
)
if not defined BL (
  echo Blender nao encontrado. Adicione o Blender ao PATH.
  pause
  exit /b 1
)
set "DEST=build\demo-%RANDOM%-%RANDOM%"
"%BL%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python openframe.py -- demo\scene.json "%DEST%"
if errorlevel 1 goto fail
echo Cena pronta em %DEST%\scene.blend
start "" "%BL%" --disable-autoexec "%DEST%\scene.blend"
exit /b 0
:fail
echo Verifique a mensagem do Blender acima.
pause
exit /b 1
