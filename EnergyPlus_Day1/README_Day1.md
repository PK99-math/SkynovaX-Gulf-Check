# SkynovaX – Day 1: EnergyPlus typical-floor model

Everything in this folder is made by scripts. No result was typed in by hand.

## What is in here

| Folder / file | What it is |
|---|---|
| `scripts/build_floor_model.py` | Builds the EnergyPlus model of one typical floor. **All inputs are in `PARAMS` at the top.** |
| `scripts/run_model.py` | Runs one case (build → expand HVAC → scripted fixes → sizing pass → annual run). |
| `scripts/run_cases.py` | Runs all 27 Day 1 cases on all CPU cores. |
| `scripts/make_figures.py` | Makes the 6 figures in `results/figures/`. |
| `scripts/run_all.py` | Does all three steps above in one go. |
| `scripts/config.py` | Paths + the fixed EnergyPlus version (26.2.0). |
| `inputs/inputs_and_sources.csv` | Every input, its value and its source (or "ASSUMPTION"). |
| `weather/` | Bahrain TMYx 2011–2025 weather + design-day files (same file as your PC simulations). |
| `models/floor_baseline.idf` | The baseline model as built (before HVAC expansion). |
| `results/day1_cases_all.csv` | One row per case: energy by end use, EUI, peaks, unmet hours, heat-gain breakdown. |
| `results/reference/` | My copy of the results. Your rerun should match it (see step 5). |
| `Day1_Report.md` | What was done, results, checks, and the self-review. |

## How to rerun it on your Windows laptop (exact steps)

> **Smart App Control blocks the Windows `energyplus.exe`.** Use the WSL (Linux inside Windows) route in
> section "Route B" at the bottom. It uses the exact same Linux build as the reference results.


**Step 1 – Install EnergyPlus 26.2.0 (the exact version matters).**
1. Open this page in your browser: https://github.com/NREL/EnergyPlus/releases/tag/v26.2.0
2. Under "Assets", download `EnergyPlus-26.2.0-4bd7a1f26f-Windows-x86_64.exe` (about 250 MB).
3. Double-click it. Keep the default install folder: `C:\EnergyPlusV26-2-0`. Click through to Finish.
4. If Smart App Control blocks the installer: download `EnergyPlus-26.2.0-4bd7a1f26f-Windows-x86_64.zip` from the same page instead,
   right-click → Extract All → extract to `C:\` and then rename the extracted folder to `C:\EnergyPlusV26-2-0`.
   If Windows still blocks `energyplus.exe`, tell me. Do **not** turn Smart App Control off just for this
   (on Windows 11 you cannot turn it back on without resetting the PC).

**Step 2 – Check EnergyPlus works.** Open **cmd** (Start → type `cmd` → Enter) and type:
```
C:\EnergyPlusV26-2-0\energyplus.exe --version
```
You should see `EnergyPlus, Version 26.2.0-4bd7a1f26f`.

**Step 3 – Install the two Python packages used for the figures** (only once):
```
python -m pip install pandas matplotlib
```

**Step 4 – Run Day 1.** In cmd:
```
cd C:\Users\khopk\OneDrive\Desktop\SkynovaX\EnergyPlus_Day1
python scripts\run_all.py
```
It takes about 10–20 minutes (27 simulations, all CPU cores). The big EnergyPlus output folders go to
`C:\SkynovaX_runs` (outside OneDrive, ~30 MB each, so OneDrive does not have to sync gigabytes).
Only the small summary files and figures are written into this folder.

**Step 5 – Check you got the same numbers.** Open `results\day1_cases_all.csv` and
`results\reference\day1_cases_all.csv` in Excel. The `EUI_kWh_m2` column should match to at least
2 decimal places (same EnergyPlus version + same weather + same scripts). If they differ, tell me which cases.

## Running a single case yourself

```
cd C:\Users\khopk\OneDrive\Desktop\SkynovaX\EnergyPlus_Day1\scripts
python run_model.py
```
To try a change, edit a value in `PARAMS` at the top of `build_floor_model.py`
(for example `wwr=0.40` → `wwr=0.60`) and run again. Put it back afterwards, or better,
add a new case to `SENS` in `run_cases.py` so the change is written down.

## Route B – WSL (use this when Smart App Control blocks EnergyPlus)

1. Start → type `cmd` → right-click **Command Prompt** → **Run as administrator** → Yes.
2. Type `wsl --install -d Ubuntu-24.04` and press Enter. Restart the PC when it asks.
3. After restart an Ubuntu window opens. Make a username and password (password stays invisible while typing).
4. In the Ubuntu window, paste these one at a time (right-click pastes):
```
sudo apt update && sudo apt install -y python3-pandas python3-matplotlib wget libgomp1
cd ~ && wget https://github.com/NREL/EnergyPlus/releases/download/v26.2.0/EnergyPlus-26.2.0-4bd7a1f26f-Linux-Ubuntu24.04-x86_64.tar.gz
sudo mkdir -p /opt/eplus && sudo tar -xzf EnergyPlus-26.2.0-4bd7a1f26f-Linux-Ubuntu24.04-x86_64.tar.gz -C /opt/eplus
sudo ln -sfn "$(ls -d /opt/eplus/*/ | head -1)" /opt/ep
/opt/ep/energyplus --version
```
5. Run Day 1:
```
cd /mnt/c/Users/khopk/OneDrive/Desktop/SkynovaX/EnergyPlus_Day1
python3 scripts/run_all.py
```
Big run folders go to `~/SkynovaX_runs` inside Linux; summaries and figures go into this folder as usual.
