@echo off
rem Download new or changed extracted data from Sophia. All settings are in sync_config.yaml.
rem Double-click this file or run it from PowerShell (.\sync.bat).
rem Uses the python of the conda environment below (no need to activate it first).
set ENV_NAME=pypsa-eur-mga-v2026.02
cd /d "%~dp0"
set PYTHONPATH=src
set PY=python
if exist "%USERPROFILE%\miniforge3\envs\%ENV_NAME%\python.exe" set PY=%USERPROFILE%\miniforge3\envs\%ENV_NAME%\python.exe
if exist "%LOCALAPPDATA%\miniforge3\envs\%ENV_NAME%\python.exe" set PY=%LOCALAPPDATA%\miniforge3\envs\%ENV_NAME%\python.exe
if exist ".venv\Scripts\python.exe" set PY=.venv\Scripts\python.exe
"%PY%" -m multiyear_analysis.sync.cli
pause
