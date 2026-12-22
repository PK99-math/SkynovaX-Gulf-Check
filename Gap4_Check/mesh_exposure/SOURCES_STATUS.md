# Mesh exposure check - source search status (15 Dec 2026, 19:50)
DOIs checked (Crossref, all resolve, none retracted): 10.1149/1.3261803 (Chen & Kelly 2010, max pit size model);
10.1149/2.023408jes (Mohammed-Ali/Woldemedhin et al. 2014, max pit size model test); 10.1149/1945-7111/abdc75 (Srinivasan et al.
2021, 304 under sea salt, 40/76 % RH, 2 yr); 10.1007/s00501-016-0447-9 (Mameng et al. 2016, Dubai 4-yr field exposure);
10.6028/jres.081A.011 (Greenspan 1977, salt humidity fixed points); 10.1115/1.3450685 (Churchill & Bernstein 1977, cylinder
convection); 10.1016/j.surfrep.2008.10.001 (Fujishima et al. 2008, TiO2 surface phenomena); 10.1007/s12517-011-0420-6
(Ghrefat & Howari 2011, UAE dust deposition); 10.1038/s41598-017-07826-0 (TiO2 anti-soiling in desert, 2017).

COULD NOT READ IN FULL (paywalled or blocked): Mameng et al. 2016 (Springer page = abstract only; OpenAlex lists no free copy;
KTH DiVA blocked to automated access; Outokumpu Acom 3/2015 only as a Scribd landing page); Chen & Kelly 2010; Srinivasan 2021
(OSTI page = abstract only; full text not reachable); Mohammed-Ali 2016 Birmingham thesis (site blocks automated access);
Woldemedhin et al. NACE 2013 (open PDF, but the field-data figure with pit depths cannot be read as text).
What IS confirmed from what could be read: Mameng 2016 abstract - 316/316L is "not always suitable" at Middle-East marine
sites; site provided by DEWA (Dubai). Woldemedhin 2013 - on 304L/316L in coastal atmospheres (Nakata et al.) pit size grew for
the first 4-5 years, then no significant increase. Chen & Kelly 2010 (publisher abstract) - field power-law exponents for
stainless steel up to ~0.6 (Muto et al.). Srinivasan 2021 abstract - at 40 % RH damage plateaus; at 76 % RH it keeps rising.
CONSEQUENCE: the numbers needed to calibrate the pit-growth Monte Carlo (A, n, maximum pit depth for 316L at a Gulf marine
site) are NOT available from open sources. Decision needed from Pratham.

## Update 15 Dec 2026 (after the run; independent review finding F14)
- Chen & Kelly 2010 (doi 10.1149/1.3261803): later read through a fetch tool's ACCOUNT of the full text (IOP page), not the
  paper itself. The 80 um bound for 316 (98 % RH, 600 ug/cm2 salt; whether "salt" is chloride or NaCl was NOT confirmed),
  the 96-year Muto power-law figure and the Nakata 4-6 yr plateau come from that account. NOT checked against the paper by a
  person. The W15 rating hangs on the 80 um number - to be confirmed (e.g. by asking a professor for the PDF, 3-4 Jan).
- Ishii et al. 2014: read via a tool account of the full-text HTML (Okinawa, Japan; 304 and 443J1 steels, not 316).
- Muto 1993: abstract + secondary only. Kure Beach (USA) values: secondary only.
- None of the pit-growth data comes from the Gulf; Mameng et al. 2016 (Dubai) is the only Gulf field study found and it is
  abstract only (an email asking the author for the paper was sent on 16 Dec; see the 17 Dec update below).

## Update 17 Dec 2026 (Gulf field papers received)
- The first author replied to the email and sent four papers from the Dubai/Riyadh field program: Mameng et al. 2016 (BHM,
  doi 10.1007/s00501-016-0447-9), Mameng et al. 2017 (Corrosion 73(7):880-891, doi 10.5006/2372), NACE CORROSION 2016 paper
  7231 and NACE CORROSION 2017 paper 8964. All four read in full. Both DOIs match at Crossref; no correction or retraction listed.
- The PDFs are kept OUT of the repository (copyrighted; .gitignore covers sources_received/). Only numbers with citations are
  used: inputs/gulf_field_data.csv; comparison in GULF_FIELD_EVIDENCE.md.
- Used as a check on W15 only, not as model inputs (option A chosen by Pratham, 17 Dec). Rating unchanged (PARTLY).
- Chen & Kelly 2010: OpenAlex lists it as free to read (bronze open access) at
  https://iopscience.iop.org/article/10.1149/1.3261803/pdf . Read 17 Dec through a fetch tool's account of that PDF. Confirmed:
  r_pit,max = 80 um for type 316 at 98 % RH and a deposition density of 600 ug/cm2; the salt "is assumed to be NaCl"
  (so chloride ~364 ug/cm2); figures at 25 C; 96 years to reach 80 um under the Muto power law (exponent 0.6); 304: 145 um in
  54 years (the text also gives 80-275 um for 304L at other potentials); field data for 316 from five sources near the sea,
  1-26 years, maximum pits 16-80 um; Nakata's 316 data come close to the bound. Stated limits: no radial mass transfer, uniform
  salt and perfect wetting assumed, no time evolution. Checked by eye by Pratham in the free PDF (17 Dec): the 96-year
  sentence for 316 and 80 um, the 600 ug/cm2 / 98 % RH condition and the NaCl assumption all match. CLOSED.
