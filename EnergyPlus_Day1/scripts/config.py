"""Paths and fixed versions. Edit EPLUS_DIR if EnergyPlus is installed elsewhere."""
import os, platform, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # the EnergyPlus_Day1 folder
EPLUS_VERSION = '26.2.0'                     # fixed version: results are only guaranteed with this one
if platform.system() == 'Windows':
    EPLUS_DIR = r'C:\EnergyPlusV26-2-0'
else:
    EPLUS_DIR = os.environ.get('EPLUS_DIR', '/opt/ep')
WEATHER_DIR = os.path.join(ROOT, 'weather')
EPW = glob.glob(os.path.join(WEATHER_DIR, '*.epw'))[0]
DDY = glob.glob(os.path.join(WEATHER_DIR, '*.ddy'))[0]
OUT = os.path.join(ROOT, 'results')          # small summary files (kept in the project folder)
os.makedirs(OUT, exist_ok=True)
# Full EnergyPlus output folders are big (~30 MB per run). On Windows keep them OUTSIDE OneDrive.
# On Linux / WSL they go to ~/SkynovaX_runs (inside Linux = fast, and not synced by OneDrive).
RUNS = r'C:\SkynovaX_runs' if platform.system() == 'Windows' else os.environ.get('SKYNOVAX_RUNS', os.path.expanduser('~/SkynovaX_runs'))
os.makedirs(RUNS, exist_ok=True)
