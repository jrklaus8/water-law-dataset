# Draft note to your supervisor: correction to the v0.3.0 report

*Draft by Claude for the PI to edit and send. Not sent. No one has seen this.*

Subject: Correction to the figure for the v0.2.x residual in the v0.3.0 supervisor report

Dear [supervisor],

In the supervisor report for v0.3.0 I gave the v0.2.x `other_water` residual as 74,607 decisions (89.2%) and described the improvement to the v0.3.0 residual as "89.2% to 8.3%". While preparing the wiki update I found that the audit's own checksum-verified table gives **57,695 (69.0%)**, with a further 15,589 decisions already `not_water_related` under the narrow immigration filter and 10,312 in substantive categories. The figures 74,607 and 8,989 are v0.3.0 totals (`not_water_related` plus `other_water`, and the substantive categories), not the v0.2.x residual. The corrected improvement is therefore **69.0% to 8.3%**.

What changed in the repository: `validation/RESIDUAL_AUDIT.md` (with a dated correction box), `validation/README.md`, the two dashboard banners, and a correction note at the top of the report. The body of the report as sent is unchanged. I did not recompute the 97.9% false-positive share or the thesis conclusions in the report, so those should be read with this correction in mind.

I also added `validation/kappa_sensitivity.py`, which reproduces the sensitivity agreement figures (κ = 0.832, 0.932, 0.821 and the 0.568 baseline) from the repository; three bootstrap bounds moved in the third decimal as a result, and the audit now states that 17 (not 19) of the UNCERTAIN/WATER disagreements were Brazilian, with 2 Dutch.

Both fixes are on `main` (PR #9). I am sorry for the error and for not catching it earlier.

[name]
