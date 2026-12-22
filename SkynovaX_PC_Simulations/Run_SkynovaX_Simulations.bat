@echo off
title SKYNOVAX - PC SIMULATIONS
cd /d "%~dp0"
echo =====================================
echo   SKYNOVAX DIGITAL TWIN - PC SIMULATIONS
echo =====================================
echo.
echo Installing / checking libraries...
python -m pip install --quiet numpy pandas matplotlib plotly pillow
echo.
echo [1/2] Solar ray-tracer (a few minutes)...
python skynovax_solar_raytrace.py
start "" "solar_twin_3d.html"
start "" "solar_summary.png"
echo.
echo [2/2] Virtual wind tunnel (about 5-10 minutes)...
python skynovax_wind_tunnel.py
start "" "wind_tunnel_animation.gif"
start "" "wind_tunnel_summary.png"
echo.
echo ALL DONE. Results are in this folder.
pause
