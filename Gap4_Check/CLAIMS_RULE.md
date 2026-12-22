# Gap 4 - rating rule for the original SkynovaX claims (FIXED BEFORE ANY CLAIM IS RATED)
Agreed by Pratham 14 Dec 2026 16:45 ("A yes, B1"); details 4 and 9 settled 16:53; written by Claude 16:46; to be committed before rating starts.

## Which claims
Every checkable claim (a number, or a yes/no statement about what the facade does) in the original SkynovaX documents:
docs/engineering/00 to 06 and 05b (the BSIC 2026 engineering documents, in SkynovaX-Adaptive-Facade/) and the public
README. The same claim made in several places = one row, all places listed. Nothing is left out because it is hard.

## The four ratings (Pratham's rule A)
- RIGHT: our result is inside the claimed range.
- PARTLY: right direction, but 2-5x off, or only true in some cases.
- WRONG: more than 5x off, the opposite effect, or physically impossible.
- NOT TESTED: we did not test it (listed honestly, with the reason).

## How the rule is applied (details Claude added so every row is rated the same way - Pratham to check before commit)
1. "Our result" = our LIKELY (central) value from the named evidence file. The ratio = the claim's nearest end of its
   range / our likely value (or the other way round if we found more), so "x off" is always >= 1.
2. A claim given as one number counts as that number +/- 10 %.
3. Outside the claimed range but less than 2x off (right direction) = PARTLY (rule A leaves this gap; it is filled
   towards the milder rating).
4. The rating uses our LIKELY value only. Our BEST case (most favourable to the claim) is shown next to it for
   every row, but does not change the rating. [Decided by Pratham 16:53, "option 1": an earlier draft (16:46) let the
   best case lift a rating from WRONG to PARTLY; Claude showed him before the commit that this would turn the main
   energy claims from WRONG into PARTLY (best case 4.4-4.9x off, likely 7.7-9.1x); he chose to drop it.]
5. "Opposite effect" = our result has the other sign, or is zero within our uncertainty (e.g. no measurable saving).
6. Yes/no claims: RIGHT if our evidence supports it, WRONG if it contradicts it or breaks physics, PARTLY if only
   under some conditions, NOT TESTED if we have no evidence. The reason is written in one line.
7. Every rating names its evidence file (and row/column), and says whether the evidence is MODELLED (EnergyPlus or
   a calculation) or from a published/measured source. Modelled is never called measured.
8. A rating is never changed to look better or worse after it is made; any change is logged in NOTES_LOG with why.
9. Claims that are only conversions of an energy number (tonnes of CO2, money, cars, share of Bahrain, towers
   needed) get the rating of the energy claim they come from, using the document's own conversion factors. The grid
   factor and the electricity price are rated separately, as inputs. (Agreed by Pratham 16:53.)

## Independent check (Pratham's choice B1)
A separate Claude agent with no memory of this work gets only the files and this rule. It re-computes every headline
number from the raw result files with its own code and re-rates every claim. Every disagreement is listed, fixed or
explained, and logged. Borderline ratings are decided by Pratham.
