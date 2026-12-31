# Cromwell Phase 1 plots 154–159 review

Reviewed the Taylor Wimpey Cromwell Place Phase 1 site plan at original pixels
around x=500–655, y=600–875. The archived source revision is recorded as
`Cromwell-Place-web_siteplan` (archived 22 December 2026). Its transform has
2.26 m fit RMSE and no independent checkpoints, so all traces remain
illustrative.

The six house footprints align with their printed labels. Each current garden
trace follows the adjacent green enclosure west of the roof. The source
indicates separate plot edges, but does not establish legal ownership, wall
construction or surveyed dimensions. The numbered bay pairs for 154, 155, 156,
157, 158 and 159 are individually linked. Plots 156 and 159 have transverse
pairs south of the roofs; 154, 155, 157 and 158 have pairs east of the roofs.
The nearby `V`-marked spaces are not assigned.

The registered source overlay is in
[cromwell-154-159-source-overlay.png](cromwell-154-159-source-overlay.png).
Magenta outlines show roofs, green outlines show indicative gardens and orange
outlines show numbered bays. The added regression checks each plot link,
garden scale, source-pixel bay position and clearance from the nearby `V`
marking.

No production geometry changed in this verification batch; the traces were
already present in the canonical site-detail generator. See
`tests/cromwell-frontages.test.mjs` for the focused fixture.
