@echo off
REM ------------------------------------------------------------
REM STEP 1: MOVE TO THE SCRIPT'S FOLDER
REM ------------------------------------------------------------
REM Double-click this file to install the requirements and start the app.
REM It always runs from the folder it sits in, so you do not need to cd anywhere.
cd /d "%~dp0"

REM ------------------------------------------------------------
REM STEP 2: DETECT THE PYTHON COMMAND
REM ------------------------------------------------------------
REM Use "python" if available; otherwise fall back to "py".
where python >nul 2>nul
if %errorlevel%==0 (set PY=python) else (set PY=py)

REM ------------------------------------------------------------
REM STEP 3: INSTALL PROJECT REQUIREMENTS
REM ------------------------------------------------------------
REM Install dependencies (first time only; may take a minute).
echo Installing requirements (first time only, may take a minute)...
%PY% -m pip install -r requirements.txt
echo.

REM ------------------------------------------------------------
REM STEP 4: START THE STREAMLIT APP
REM ------------------------------------------------------------
REM Launch the app and keep this window open while it runs.
echo Starting the app. Your browser should open. If not, go to http://localhost:8501
echo Keep this window open while you use the app. Close it to stop the app.
echo.
%PY% -m streamlit run app.py

REM ------------------------------------------------------------
REM STEP 5: PAUSE ON EXIT
REM ------------------------------------------------------------
REM Show any error message and wait for a key press before closing.
echo.
echo The app stopped. Read any error above, then press a key to close.
pause
