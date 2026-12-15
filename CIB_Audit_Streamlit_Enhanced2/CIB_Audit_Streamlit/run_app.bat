@echo off
cd /d "%~dp0"
echo Installing requirements (first run only)...
py -m pip install -q -r requirements.txt
echo Starting the audit app - your browser will open shortly.
py -m streamlit run app.py
pause
