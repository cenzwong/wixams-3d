# Street view and drawing registration

Compared against 4501639 using the existing carriageway detector. The count fell from 99 to 60, with no newly flagged building IDs. The 20 Taylor Wimpey conflicts with mapped roads, one Taylor Wimpey plan conflict and 18 Barratt approved layout conflicts no longer trigger the detector. Other developers still have conflicts. Building overlaps fell from 38 to 31. Kerb-only hits increased from 41 to 46. These are model checks, not evidence that a street was built as drawn.

## Evidence and decisions

- Taylor Wimpey phase 1 and 2 use separate similarity fits to mapped junctions. The pixel and local metre pairs are stored in controlPairsPxXZ in data-src/digitised/tf_all_locked.json. The same transform was applied to the existing traces by inverting the previous registration first. Block 35 was retraced on the roof of plot 105. The retained fit errors are 2.26 and 2.17 m respectively. No independent check points were available. Treat both overlays as approximate.
- The raw OSM tiles supply Verde Avenue, Sage Road and Mahogany Road. The planned loop joins the mapped Mahogany centreline at a shared T junction. The proximity regression test excludes a perpendicular shared-node radius from duplicate-road detection. The independent topology report remains unchanged in method.
- For Willow Grove the council V41009-102-O street network is reconciled with the 2B drawing near 515 and 567. The join is interpolated. The roofs opposite Hazel Road use the 1B sales sheet for plots 391–397, with source pixels recorded in geometryTrace. Council references describe the planning context. Plot 475 uses an estimated shared depth and width based on 476. Front fences inconsistent with the 1B entrances are omitted.
- Garden and landscape checks preserve the input records and record omissions by original index in site-details metadata. Planters are decorative. The walkthrough uses a level plane, simplified collision tests and a 210 m detail radius refreshed after 35 m of travel. Bridges, kerb heights, slopes and legal boundaries are not modelled for navigation.

Run npm run data:check, npm run build and npm test. Inspect the audit files alongside the drawings before relying on a location.
