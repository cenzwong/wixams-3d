# Barratt 2B block and Norbury area review

## Plot 255

The 2B sheet shows two 255 parking labels north of the roof. The
existing eastern bay was retained and the adjacent western bay added.
No private lawn boundary is identifiable at the sheet edge. The QA
queue records this as parking only.

The grey block at V2-BARRATT-31P2-10 is a shared affordable block
on the source sheet. Its associated 481/482 lawn traces remain withheld
as shared block geometry. The queue records it for shared review.

## Norbury design references

The Barratt Norbury End TF and Mid TF planning drawings give 1,106
and 1,117 ft² respectively. These are other-site design references.
For matching three-storey Barratt Norbury houses on the 1B and 2B
sheets, the budget panel offers this range only when reference evidence
is explicitly enabled. It does not establish a Willow Grove unit's
measured internal area. Verify individual elevations and floor plans
before treating a rate as exact.

- [End TF planning drawing](https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=10.pdf&imageId=55129&isPlan=True&module=PLA&planId=45129&recordNumber=86155)
- [Mid TF planning drawing](https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=09.pdf&imageId=55130&isPlan=True&module=PLA&planId=45130&recordNumber=86155)

## Budget filter

The shared budget panel filters both renderers by stable site-plan ID.
Plans with the same display name include their ID in the option label.
The filter combines with village, developer and inclusive budget limits.

## Local visual review

Open `docs/qa/alignment-overlays.html` through a local HTTP server to compare
source plans with the map geometry for a corner house, terrace and shared
roof. Each case has identical before/after crops at context and detail zooms.
Run `python3 scripts/build_alignment_overlays.py` to regenerate the report.
The report references existing local source assets and omits withheld garden
boundaries. It is an illustrative review aid, not a survey or proof of ownership.

## Magnolia Way · R8 Plot 235

The R8 sales sheet labels two side-by-side bays 235, immediately north of
both 234 bays. The shared divider is retained. The trace uses the same
source transform as the lawn, and passes the road and building checks.

## Northern R8 parking court

The sales sheet shows one labelled 335 bay west of the yellow roof and
two 336 bays in the western column of the adjoining north court. The
neighbouring column is excluded from 336. All three pass display checks.

## R8 Plot 337 angled roof

The sales sheet places the angled roof east of the 336/337 parking court.
The previous nearby OSM match covered part of that court in the sheet
projection. The display trace now follows the printed roof and retains the
old OSM footprint as a separate reference. Plot identity, construction status,
postcode and UPRN remain unverified. Two 337 bays are traced. The garden
boundary still needs review. Source inventory counts are calculated from the
published geometry classifications.

### Plot 337 garden conflict

The candidate rear lawn on the sales sheet intersects nearby OSM building
way 1501405668 in the current registration. Building identity and the
legal boundary remain unverified. No 337 lawn or fence is displayed.
The shared data loader validates source-backed garden outlines and only
publishes unique exposed fence edges to all views and walking collisions.

## R8 Plots 319–322

The sales sheet shows two paired roofs east of the numbered parking strip.
The display traces retain the former OSM footprints as references and mark
construction and plot identity unverified. Six marked bays for 320–322 pass
clearance. The two 319 marks overlap nearby OSM way 1502853458 in the current
registration and remain unassigned. Visitor spaces marked V are excluded.
Private gardens in this row still need review.

## Royal Gardens vector lawn review

The Abbey 06253-03 SVG contains lawn polygons and building outlines.
The publisher links a lawn only when one house shares at least 2 m
of a near-collinear edge and the house has only one candidate lawn.
The display checks still withhold polygons intersecting buildings,
roads or another garden. The linked shape is indicative and does
not establish ownership. No fences are inferred from the colour fill.
