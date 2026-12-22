"""One command to redo all of Day 1:  python scripts\\run_all.py
1) checks the EnergyPlus version, 2) runs all 27 cases in parallel, 3) makes the figures."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_model
run_model.check_version()
subprocess.run([sys.executable, os.path.join(HERE, 'run_cases.py'), 'all'], check=True)
subprocess.run([sys.executable, os.path.join(HERE, 'make_figures.py')], check=True)
print('Day 1 done. Compare results\\day1_cases_all.csv with the copy in results\\reference\\')
