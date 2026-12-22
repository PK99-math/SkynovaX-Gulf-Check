# SkynovaX: do the facade claims hold up in the Gulf?

**Pratham Khopkar · Manama, Bahrain · December 2026**

**What I did.** SkynovaX is an adaptive building facade I designed (2nd place, Junior division, Bahrain Student's Science and Innovation Congress 2026). Its design documents make large energy, water and CO2 claims. I tested them myself with EnergyPlus 26.2.0 (the US Department of Energy's official building simulation program), real weather for six Gulf cities, today's and future climates, and real products from manufacturer data sheets. Every input has a named source or is labelled as an assumption, and every pass/fail rule was saved in git before the results it judged.

**What I found.**
- **The big claims do not hold.** Tested energy savings reach only 6–21 % of the low end of what was claimed (about 5–17 times too high). The phase-change material gives no measurable saving, because Bahrain summer nights are too warm for it to refreeze.
- **Of 107 checked claims:** 21 RIGHT, 20 PARTLY, 29 WRONG, 37 NOT TESTED.
- **Water and CO2 layers fail for physical reasons:** fog is too rare in Bahrain (about 8 fog hours a year), a vertical wall collects about 0.1 L of dew per m² a year (412 claimed), and releasing captured CO2 with grid heat emits more CO2 than the tiles remove.
- **One layer works: exterior window film.** It saves about 2.6–3.2 % of a typical existing tower's electricity in the model. This is not robust: about 1.2–3.4 % when towers are matched to measured Gulf energy use, and close to zero with 24-hour air-conditioning and electric reheat.
- **Its real value is heat safety.** With air-conditioning sized for today, 40 of 96 future-climate cases run short of cooling for over 300 hours a year without film and none with it. In an 8-hour power cut the film keeps the hottest office 3–5 °C cooler.
- **The 316L fog mesh's 15–25-year life depends on the site.** Measured Gulf field data show 316L pitting deep enough to pierce the likely wire within about 2 years on the shore, and no pits 14 km inland after 4 years.

**Limits.** All energy numbers are modelled, not measured. The model tower uses less energy than measured Gulf offices; air-conditioning type, film prices in Bahrain and the weather files' sun timing are uncertain. The full list is in the report.

**Next.** Measurements on a real building or test box, Bahrain prices, and lab tests of the coating and mesh.

*Full report, data and scripts: https://github.com/PK99-math/SkynovaX-Gulf-Check · DOI: https://doi.org/10.5281/zenodo.25534055*
