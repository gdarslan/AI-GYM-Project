@echo off
rem Starts the whole AI Gym Coach (AI model, API and screens) and opens it in the browser.
rem Double-click this file. Close this window to stop the app. Details: launch.py
title AI Gym Coach
cd /d "%~dp0"
python launch.py %*
if errorlevel 1 pause
