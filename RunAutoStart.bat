@echo off
cd /d "%~dp0"
echo Running Antigravity Automation...
python AutoStartChat.py
timeout /t 5
