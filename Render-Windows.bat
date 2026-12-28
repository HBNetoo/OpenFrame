@echo off
setlocal
cd /d "%~dp0"
set "PLAN=%~f1"
set "NAME=%~n1"
if not defined PLAN (
  set "PLAN=%CD%\demo\scene.json"
  set "NAME=scene"
)
set "BL=blender.exe"
where blender.exe >nul 2>&1
if errorlevel 1 (
  set "BL="
  for /d %%B in ("%ProgramFiles%\Blender Foundation\Blender *") do if exist "%%~fB\blender.exe" set "BL=%%~fB\blender.exe"
  if exist "%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe" set "BL=%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe"
)
if not defined BL (
  echo Blender nao encontrado. Adicione o Blender ao PATH.
  goto fail
)
where ffmpeg.exe >nul 2>&1
if errorlevel 1 (
  echo FFmpeg nao encontrado. Adicione o FFmpeg ao PATH.
  goto fail
)
set "DEST=build\%NAME%-preview"
set "RESUME="
if exist "%DEST%\openframe.json" set "RESUME=--resume"
"%BL%" -b --factory-startup --disable-autoexec --python-exit-code 1 -P openframe.py -- "%PLAN%" "%DEST%" --scale 30 --samples 6 --bounces 0 --render %RESUME%
if errorlevel 1 goto fail
"%BL%" -b --factory-startup --disable-autoexec --python-exit-code 1 -P encode.py -- "%DEST%" --soften-noise
if errorlevel 1 goto fail
if not exist "%DEST%\captions.srt" goto done
"%BL%" -b --factory-startup --disable-autoexec --python-exit-code 1 -P encode.py -- "%DEST%" --burn --soften-noise
if errorlevel 1 goto fail
:done
start "" "%DEST%"
exit /b 0
:fail
echo Confira a mensagem acima. Se mudou o projeto, renomeie a pasta de saida antes de rodar de novo.
pause
exit /b 1
