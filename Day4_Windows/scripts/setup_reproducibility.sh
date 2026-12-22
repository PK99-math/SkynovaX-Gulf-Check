#!/usr/bin/env bash
# Day 4A step 1 - reproducibility package (DAY4_PLAN.md item R13).
#  1. writes ENVIRONMENT_<date>.txt: exact software versions and the computer used
#  2. puts the SkynovaX project folder under git (version control), so every later change is recorded
# Run from Ubuntu:   bash Day4_Windows/scripts/setup_reproducibility.sh      (inside the SkynovaX folder)
set -e
cd "$(dirname "$0")/../.."                       # -> SkynovaX folder
STAMP=$(date +%Y-%m-%d)
ENV=ENVIRONMENT_${STAMP}.txt
{
  echo "SkynovaX - software environment, recorded $(date -Iseconds)"
  echo; echo "== Operating system";      lsb_release -ds 2>/dev/null || cat /etc/os-release | head -2; uname -srm
  echo; echo "== Computer";              lscpu | grep -E "Model name|^CPU\(s\)" ; free -h | head -2
  echo; echo "== EnergyPlus";            /opt/ep/energyplus --version
  echo; echo "== Python";                python3 --version
  echo; echo "== Python packages (version used by the scripts)"
  python3 - <<'EOF'
import importlib
for m in ('numpy', 'pandas', 'scipy', 'matplotlib', 'SALib', 'sklearn', 'pvlib'):
    try:
        mod = importlib.import_module(m); print(f'{m:12s} {getattr(mod, "__version__", "?")}')
    except Exception:
        print(f'{m:12s} not installed')
EOF
  echo; echo "== Other tools";           git --version; sha256sum --version | head -1
  echo; echo "== Weather data (not in git; fingerprinted in MANIFEST files)"
  echo "Bahrain + 5 Gulf cities: climate.onebuilding.org TMYx 2011-2025 (EnergyPlus_Day1/weather, weather_gulf)"
  echo "Future: Future Weather Generator, CMIP6 ensemble, SSP1-2.6/2-4.5/3-7.0/5-8.5, 2050s/2080s (EnergyPlus_Day1/weather_future)"
} > "$ENV"
echo "written: $ENV"

# ---------------- git
if [ ! -d .git ]; then
  git init -q
  git config core.autocrlf false        # keep files byte-identical (fingerprints must not change)
  git config core.fileMode false        # Windows folder: ignore file-permission noise
  git config user.name  "Pratham Sumeet Khopkar"
  git config user.email "PK99-math@users.noreply.github.com"
fi
cat > .gitignore <<'EOF'
# Not kept in git (too big, duplicates or generated). Big inputs are fingerprinted in the MANIFEST_*.sha256 files instead.
EnergyPlus_Day1/weather_future/
*.zip
__pycache__/
*.pyc
*:Zone.Identifier
EOF
git add -A
git commit -q -m "SkynovaX project state at the start of Day 4A (Days 1-3 complete)" \
  -m "Days 1-3: EnergyPlus models, results, reviews and fingerprints. Environment recorded in $ENV." \
  -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
echo; git log --oneline | head -3
echo "files in git: $(git ls-files | wc -l)"
