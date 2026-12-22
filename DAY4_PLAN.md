# SkynovaX – Day 4 plan (written 6 Dec 2026, to run in two sessions: 4A and 4B)

**Goal.** Days 1-3 showed that the only SkynovaX layer that really works is the **window layer** (solar-control film or
glass): 1-8 % of a Gulf tower's electricity. Day 4 answers, to industry standard:
*Which real window product works best, in which Gulf city, how sure are we, does it still work in the 2050s and 2080s,
does it pay back, and does our model agree with measured buildings?*

Same rules as every day: every number from EnergyPlus, measured data or a named source (or labelled ASSUMPTION);
ranges, not single numbers; reproducible scripts; honest limits; self-review before "done".
No LLM produces any number. The surrogate model learns only from our own EnergyPlus results.

---

## 1. What a critical reviewer could attack, and how Day 4 answers it

| # | Possible criticism | How Day 4 deals with it |
|---|---|---|
| R1 | "The film values are invented." | Use **real products**: manufacturer data sheets (SHGC, visible transmittance, U-value) for window films and solar-control glass, plus the published physical limit of heat-blocking vs daylight (light-to-solar-gain ratio). |
| R2 | "A dark film saves energy but makes offices gloomy." | **Daylight is a second objective**: EnergyPlus daylight sensors give hourly desk illuminance; we report useful-daylight hours and the glare index, and lighting energy is already in the model. |
| R3 | "You only tested Bahrain, and today's weather." | **6 cities × 9 climates** (today + 2050s/2080s × 4 emission scenarios, your FWG files). |
| R4 | "Future weather files run hot." (known Day 1 limit) | Compare each city's FWG *present-day* file with the TMYx 2011-2025 file, **quantify the offset**, and report future results both raw and offset-corrected. |
| R5 | "The AC was re-sized every time." | Future runs keep the **AC sized for today's climate** (that is how real towers will face 2050). Retrofit vs new-design results are both reported (Day 3 method). |
| R6 | "Residential runs had too many unmet hours." | **Fix the fan-coil sizing** (latent capacity) and re-run the residential baseline; all Day 4 cases must stay under 300 unmet hours or be flagged. |
| R7 | "Your model was never checked against reality." | (a) Compare baseline energy use with **published measured Gulf office/residential energy use**; (b) compare our film savings with **published measured field studies** of window films in hot climates. |
| R8 | "The CO2 numbers use the doc's 0.902 kg/kWh grid factor." | **Verify Bahrain's grid emission factor** against official/international sources; if different, recompute all CO2 results (Days 2-4) and state it. |
| R9 | "Is it worth the money?" | **Cost and payback**: real installed film/glass prices, Bahrain EWA tariffs AND the unsubsidised cost of electricity, film lifetime and degradation, discount rate -> payback, lifetime saving, cost per tonne CO2, with ranges. |
| R10 | "The AI is a black box / just memorises." | Pass/fail tests fixed **before** seeing results (section 2): beat simple baselines, learning curve, leave-one-city-out test, honest prediction intervals, active learning. |
| R11 | "Sensitivity on a surrogate inherits its errors." | Sobol indices with bootstrap error bars, cross-checked against Day 3's direct results; surrogate error reported next to them. |
| R12 | "The 'optimal' design is tuned to one perfect case." | **Robust choice**: best across all buildings, cities and futures (worst-case and median), then **confirmed with real EnergyPlus runs**. |
| R13 | "Can anyone repeat this?" | Software versions recorded, project put under **git**, fingerprints of all files, one README with the run order. |
| R14 | "A future power cut in a hotter climate?" | Repeat the Day 2 power-cut test with 2080s weather, with vs without the window layer. |

---

## 2. Pass / fail criteria, fixed in advance (pre-registered)

Written now, before any Day 4 result exists, so they cannot be bent afterwards.

| Check | Must reach | If it fails |
|---|---|---|
| Surrogate accuracy on unseen runs (saving, % of electricity) | R2 >= 0.95 and mean error <= 0.3 percentage points | More training runs (active learning); if still failing, no surrogate results are used |
| Leave-one-city-out | mean error <= 0.5 points on the city never seen | Report the surrogate as Bahrain/seen-cities only |
| Beats simple baselines | >= 30 % less error than a linear model; far better than "always the average" | Use the simpler model or no surrogate |
| Learning curve | error falls as training data grows, and has flattened by the final size | Run more cases before trusting it |
| Prediction intervals (90 %) | 85-95 % of unseen runs fall inside them | Widen / recalibrate and say so |
| Optimum confirmation | real EnergyPlus result inside the surrogate's 90 % interval | Report the EnergyPlus number, flag the surrogate |
| Baseline sanity | baseline energy use inside published Gulf measured ranges | Investigate before continuing |
| Unmet cooling hours | <= 300 h in every reported case | Flag and exclude, reported both ways |
| Numerical checks | timestep and solver checks within 1 % on savings | Use the more accurate setting |

---

## 3. Session 4A (about 4 h; your hands-on time about 30-40 min)

| Step | What | Who | Time |
|---|---|---|---|
| 4A.0 | Verify all files against `MANIFEST_2026-12-03_final.sha256` (only the status file should differ) | you (1 command) | 2 min |
| 4A.1 | Record software versions (EnergyPlus, Python, packages, Ubuntu); set up git in the project folder | you (3-4 commands) | 10 min |
| 4A.2 | Research and table: real window films and solar-control glass (manufacturer data sheets), physical limit, prices, lifetimes; Bahrain tariffs and unsubsidised electricity cost; verified grid emission factor; measured Gulf building energy benchmarks; measured window-film field studies | Claude (web sources, all cited in an inputs table) | ~1 h, while 4A.4 runs |
| 4A.3 | Fix residential fan-coil sizing; add daylight/glare outputs to the model; check every city has design-day data; quantify the future-weather offset (R4) | Claude, then you run a small check (~10 runs) | 30 min |
| 4A.4 | **Main 4A runs** (resumable, about 2 h): (a) climate stress test: SkynovaX + slender glass tower, 6 cities × 9 climates, with/without window layer, AC sized for today (~216 runs); (b) real products: ~8 films/glass × 6 cities × 2 towers, today's climate (~100 runs); (c) 2080s power cut, 6 cities (~24 short runs) | you start 1 command | ~2 h computing |
| 4A.5 | Analysis: city/climate results, product ranking, payback and cost per tonne CO2, comparison with measured data, CO2 recomputed if the grid factor changes | you run 1 command; Claude reviews | 20 min |
| 4A.6 | Self-review 4A, fingerprints, status update | Claude + 1 command | 10 min |

## 4. Session 4B - ORIGINAL version (SUPERSEDED on 11 Dec 2026 by section 8 below)

| Step | What | Who | Time |
|---|---|---|---|
| 4B.0 | Verify files; install scikit-learn (1 command via apt) | you | 5 min |
| 4B.1 | **Training runs**: Latin Hypercube over building inputs + window product properties + city + climate, paired with/without layer, daylight outputs included (~300 runs) | you start 1 command | ~1.5 h |
| 4B.2 | **Surrogate**: gradient boosting vs small neural network vs Gaussian process vs linear baseline; grouped splits (no pair split across train/test); learning curve; leave-one-city-out; conformal 90 % intervals | you run 1 command; Claude reviews | 15 min |
| 4B.3 | **Active learning**: the model picks ~3 × 50 new cases where it is least sure; EnergyPlus runs them; retrain; error must drop | you start 1 command per round | ~1 h |
| 4B.4 | **Sobol indices** (first-order and total, with bootstrap error bars) on the accepted surrogate; compare with Day 3 | script | 5 min |
| 4B.5 | **Robust best window product** per city and overall (energy vs daylight trade-off; worst-case and median over buildings and futures); **confirm the top designs with ~30 real EnergyPlus runs** | you start 1 command | ~30 min |
| 4B.6 | Day 4 verdict table, self-review, fingerprints, status update, README with run order | Claude + 1 command | 20 min |

---

## 5. What you will need to do or have

- Laptop plugged in, sleep set to Never, Ubuntu open.
- Installs (exact commands given at the time): scikit-learn via `apt` (4B). Possibly one `pip` package; nothing else.
- **Optional but valuable (real-world data):** if you can, ask one Bahrain window-film installer for a price per m2 for
  a spectrally selective film, installed on an office tower. A real local quote beats any web price.
- Disk: about 1 GB more inside Ubuntu.

## 6. What Day 4 will NOT do (stated honestly in the report)

- No measurements on a real building or film sample (needs the ESP32 test box later).
- No Radiance/ray-traced daylight or annual glare simulation; daylight comes from EnergyPlus's simpler daylight method.
- Each city uses the same ASHRAE 90.1-2019 baseline building, not each country's own energy code (comparable across
  cities; local-code baselines would be a later study).
- Typical-year weather only (no individual extreme years beyond the future-climate files).

## 7. Files Day 4 will produce

`Day4_Windows/` with `inputs/` (product, price, tariff, grid-factor, benchmark and field-study tables, each with sources),
`scripts/` (runs, surrogate, active learning, Sobol, optimiser, analysis), `results/` (CSV + figures + summaries),
`DAY4_REVIEW.md`, an updated `PROJECT_STATUS_READ_FIRST.md`, a new fingerprint list and a `README_RUN_ORDER.md`.


---

## 8. Session 4B - FINAL plan (agreed with Pratham on 11 Dec 2026, after 4A; replaces section 4)

**Goal:** a model that genuinely learns the physics of our EnergyPlus tower model, is tested harder than usual, and is
used to find the best window choices with several goals at once - then confirmed with real EnergyPlus runs.
No LLM produces any number. The model learns only from our own EnergyPlus results. No large deep-learning model just
for show: with ~1,000 training runs it would be worse and harder to defend.

### 8.1 Data
- Existing: the 696 Day 4A runs (+ Day 3 pairs as an extra check set).
- New training runs (~300): Latin Hypercube over tower (floor-plate size, glass share), window U / SHGC / VT
  (only physically possible glass: light-to-solar-gain ratio <= 2.5, the published practical limit of coated glass),
  city (6), climate (today + futures), air system (electric reheat / cooling-only), lights, plugs, setpoint, chiller COP,
  leakage. Each sample paired: base glass vs new glass (same building).
- Outputs learned: electricity saving (%), cooling-hour resilience (unmet hours), summer-afternoon demand cut, daylight
  at 3 m (DA300), glare. Cost and payback are calculated afterwards from the sourced price tables (not learned).

### 8.2 Upgrades (all six)
| # | Upgrade | What it means |
|---|---|---|
| U1 | Physics + AI hybrid | a simple physics estimate (heat blocked by the glass / AC efficiency, from the weather file) is computed first; the AI learns only the correction. Compared with pure AI. |
| U2 | AI must obey physics | tested on purpose: lower SHGC must never raise cooling; more glass with the same product must not lower solar gains; etc. Violation rate reported; gradient boosting with monotonic constraints as the fix. |
| U3 | Several goals at once | electricity saving, daylight, resilience (2080s unmet hours), cost -> the set of best trade-offs (Pareto front), not one "best". |
| U4 | Smart search | Bayesian-style search on the trained model for the best trade-offs, then the chosen designs re-run in EnergyPlus. |
| U5 | Explanations | SHAP (which input pushed each prediction) cross-checked against Sobol indices and against Day 3's direct sensitivity results. |
| U6 | "Don't trust me here" | an out-of-range detector (distance to the training data + model disagreement) that flags new buildings unlike anything learned; tested on the left-out city. |

### 8.3 Models compared
Always-the-average and linear (baselines), gradient boosting (with and without monotonic constraints), small neural-network
ensemble, Gaussian process; each pure and as hybrid (U1). Grouped splits (a base/product pair never split).

### 8.4 Pass / fail rules (pre-registered NOW, before any 4B result)
| Check | Must reach | If it fails |
|---|---|---|
| Accuracy on unseen runs (saving, % points) | R2 >= 0.95 and mean error <= 0.3 | more runs (active learning); still failing -> no surrogate results used |
| Leave-one-city-out | mean error <= 0.5 points | model reported for seen cities only |
| Beats baselines | >= 30 % less error than linear | simpler model used |
| Hybrid (U1) adopted only if | >= 10 % less error than pure AI on leave-one-city-out | pure AI kept, result reported |
| Physics rules (U2) | 0 violations on the test grid for the adopted model | constrained model adopted, violation rates of all models reported |
| 90 % prediction intervals | 85-95 % coverage on unseen runs | recalibrated, stated |
| Out-of-range detector (U6) | flags >= 80 % of the left-out city's worst-predicted cases | reported as weak |
| SHAP vs Sobol (U5) | input rankings agree (Spearman >= 0.8) | disagreement explained |
| Optimum confirmation (U4) | >= 85 % of confirmed designs: EnergyPlus inside the model's 90 % interval | EnergyPlus numbers reported, model flagged |
| Learning curve | error falls and flattens by the final size | more runs |

### 8.5 Order and time (~6-7 h, 2 sittings; Pratham's hands-on time ~40 min)
| Step | What | Time |
|---|---|---|
| 4B.0 | file check, install scikit-learn (apt) and shap (pip) - exact commands at the time | 10 min |
| 4B.1 | Claude writes and tests the scripts; Pratham starts ~300 training runs | ~1.5 h computing |
| 4B.2 | models + hybrid + physics-rule tests + learning curve + leave-one-city-out + intervals | 20 min |
| 4B.3 | active learning, 3 x ~50 runs | ~1 h computing |
| 4B.4 | Sobol + SHAP + out-of-range detector | 15 min |
| 4B.5 | multi-goal search (Pareto front), ~30-50 confirmation runs in EnergyPlus | ~45 min |
| 4B.6 | Day 4 verdict, self-review, fingerprints, git | 20 min |
