# Location navigation browser review

Tested the built static site with headless Chromium at 390 × 844 and
1440 × 844. WebGL used SwiftShader. Both WebGL and forced SVG were
exercised at each size.

The location picker selected Cromwell Place, Greenway View and
Tilia · Greenway View in sequence. The breadcrumb showed the village,
development and developer. Browser Back returned to Greenway View.
No page errors were observed. Indicative fences were off on initial load.

The SVG run used touch emulation at 390px. Selection was driven through
the browser automation API. Physical touch, screen-reader operation and
GPU-specific rendering remain unverified. Camera padding and label
legibility still need visual checks at the target device scale.

After the review, extent fitting was adjusted to expand camera distance
and orthographic height for portrait aspect ratios. The scale calculation
has a unit test. Physical-device framing remains to be checked.

## Live SVG review · 30 December 2026

On the deployed site at 1200 × 800, followed Whole town → Cromwell Place
→ Greenway View → Tilia. Selected Plot 52; its details panel opened with
the developer, illustrative-plan note, unknown price state and publisher
reference visible. Browser Back returned to the Tilia parcel and cleared
the plot selection. Whole Town reset returned to the town extent and
removed the selected plot from the URL. The village and development
breadcrumbs updated at each step.

This review used the SVG fallback (`fallback=svg`) in Chrome. It confirms
the live selection and history flow at this desktop size. It does not
cover WebGL, 390 × 844 or 1440 × 844 live rendering, physical touch,
screen-reader use or GPU-specific output; existing automated checks still
cover both target viewport widths.

## Deployed SVG desktop details and keyboard review · 30 December 2026

At the visible Cloud Chrome window size of 1180 × 740, opened the deployed
source-plans route and selected Plot 476 with Tab then Enter. The plot card
remained visible at the lower right with the plot name, asking-price date,
source-revision caveat, publisher link, representative-image note and
“Publisher link only” status. The parcel label and card text were readable at
this size. Tab moved through the development selector, Whole Town and
breadcrumb controls, plot selector and Indicative fences checkbox. The active
control displayed a visible focus outline. This is a keyboard and desktop
layout check in Chrome's SVG fallback; it does not establish screen-reader
semantics, physical-touch usability, other viewport sizes or WebGL rendering.

With Plot 476 still selected, toggled Indicative fences on and off using the
focused checkbox's Space key. The displayed garden-edge lines appeared with
the option on and disappeared when it was cleared; the plot selection, card
and camera extent stayed in place. This verifies SVG visibility and state
restoration only. It does not test whether visible fences obstruct a WebGL
walk or whether open paths and crossings remain traversable.

## Live 3D route check · 30 December 2026

Opened the deployed source-plans route with `dim=3d` in the cloud browser.
The app logged that Three.js could not create a WebGL context: the browser
reported `GL_VENDOR = Disabled`, `GL_RENDERER = Disabled`, and `Sandboxed =
yes`, followed by the app's “WebGL unavailable, mounting interactive 2D SVG
map fallback” warning. The route therefore displayed the 2D fallback and did
not exercise walking, camera motion, collision, or frame timing. This is a
browser capability limit, not evidence that the production WebGL path fails
in a GPU-enabled browser. Repeat the N2 walk and timing review in a browser
with WebGL enabled, then on a physical device.

## SwiftShader responsive and walk check · 30 December 2026

Ran headless Chromium with SwiftShader against the local built application at
390 × 844 and 1440 × 844. WebGL contexts mounted at both sizes, with no page
errors. Before the mobile fix, the 390 px top bar had a 366 px panel while its
controls extended to x=401. The controls now wrap inside the panel; the
document remains 390 px wide and the Sources & Inventory button ends at x=367.
Desktop controls remain within the 1416 px panel.

Starting Walk with no selected plot previously spawned at the town camera
target on Cedarwood Circle, despite showing the Plot 476 shortcut. The walk
target now defaults to `V2-BARRATT-476`; the browser HUD reported Alder Street
at both viewport sizes. Exit restored the non-walking UI and the URL without
page errors. The new resolver regression covers selected-plot priority,
Plot 476 default, and no-match behavior.

The full WebGL navigation flow also passed at both sizes: Whole town →
Cromwell Place → Greenway View → Tilia → Plot 52 → browser Back → Reset.
Back returned to Tilia and cleared the plot selection. Reset returned to
Whole town. The mobile detail sheet initially intercepted the bottom-right
Reset button; reserving an 88 px lower strip for the HUD made the control
tappable with the details panel open.

The software renderer produced only two to three animation frames over 1.8 s
in this environment. Treat that as a SwiftShader limitation and do not infer
physical-device performance. Walking past 475, live fence-toggle collisions,
and device frame timing still need a GPU-enabled physical-device review.

## Deployed `ab24b8e` mobile smoke · 30 December 2026

After Pages run 316 succeeded, opened the deployed Plot 52 deep link at
390 × 844 using SwiftShader. WebGL mounted; the detail sheet showed Plot 52;
the Reset button was the topmost hit target with the sheet open. Reset returned
to Whole town. Walk then opened with Alder Street in the HUD and exited without
page errors. This verifies the deployed mobile layout and start/exit path, not
physical-device performance.


## Live Pages browser availability check · 30 December 2026

Revisited the deployed Wixams map in Cloud Chrome at the source-plans route. The visible page mounted the 2D SVG fallback; a read-only capability probe reported no WebGL context and zero canvases. The live walking HUD and renderer-level fence toggle were unavailable in this browser. Do not count this as a passed live-walk check or a deployed WebGL failure. The existing SwiftShader start/exit and collision tests remain useful software-renderer evidence, while a GPU-enabled browser/device is still needed for moving-camera and live fence-collision review.

## Navigation regression refresh · 31 December 2026

Ran `scripts/check-navigation-browser.mjs` against the built app at code
commit `55dac5e`. Chromium passed SVG fallback and WebGL-with-SwiftShader at
390 × 844 and 1440 × 844. At both sizes it completed Whole town → Cromwell
Place → Greenway View → Tilia → Back → Forward → reload → reset → Back.
The final picker, breadcrumb and URL state agreed; the mobile detail sheet
stayed below the selected map centre; and there were no page errors.

These are automated browser checks. The 390 px context emulates touch and
does not establish physical-touch or screen-reader acceptance. SwiftShader is
a software renderer, not a GPU performance check. Saved captures:

| Renderer | 390 × 844 | 1440 × 844 |
| --- | --- | --- |
| SVG | [capture](navigation-swiftshader-2026-12-31/svg-390.png) | [capture](navigation-swiftshader-2026-12-31/svg-1440.png) |
| WebGL / SwiftShader | [capture](navigation-swiftshader-2026-12-31/webgl-390.png) | [capture](navigation-swiftshader-2026-12-31/webgl-1440.png) |

The separate [walk recheck](source-plan-walk.md)
covered Plot 476 and a Cromwell terrace with indicative edges toggled before
entry. Its stepped captures verify restoration and show sampled street views;
they do not test continuous motion or fence collisions.


## Live R8–R9 private garden overlay review · 31 December 2026, 19:06 UTC

On the deployed SVG route at a 1200 × 864 browser window, selected Willow
Grove → Barratt Homes → Parcels R8–R9 → Plot 148. Before the display fix,
private garden fills remained visible when the “Indicative plot edges” control
was off. After the update, `fences=0` hides private garden fills and edge
marks while public greens and water remain visible. Enabling the control
shows the indicative garden shapes and edge traces; disabling it hides both
again without changing the selected plot, detail card or camera extent.

The card showed the plot type, dated asking observation, source note,
publisher floor-plan link and publisher-only rights caveat. This was a
desktop 2D SVG fallback check. It verifies the display toggle and navigation,
not garden boundary accuracy, WebGL, GPU-specific output, physical touch or
screen-reader behavior. Pages run [524](https://github.com/cenzwong/wixams-3d/actions/runs/53022135448)
passed the data check, full suite, build and deployment; Navigation browser
run [28](https://github.com/cenzwong/wixams-3d/actions/runs/53022135407) passed.


## Direct deployed SVG check · 31 December 2026, 20:49 UTC

Opened the deployed source-plan URL in Chrome; the page rendered the SVG fallback at 1180 × 757. Selected Village 3 · Cromwell Place → Greenway View → Tilia Homes · Greenway View · Tilia. The breadcrumb tracked each location. The plot picker populated; selecting Plot 129 · The Wickmere opened a card with Tilia Homes, two bedrooms, an unknown price, the publisher brochure link, and the illustrative roof/elevation note. The town-scale labels and selected card fit in the observed viewport.

Browser Back returned to the Tilia parcel and cleared the plot selection. The Whole Town button reset the URL and view to the town extent and removed the plot picker/card. This live check used Playwright `selectOption` and browser history. It was not a keyboard or physical-touch check. It did not test screen-reader behavior, a mobile viewport, WebGL, or hardware GPU rendering.


## Requested 3D route renderer check · 2026-12-31 20:56:47 UTC

Opened the deployed `#cv=source-plans&dim=3d` URL in Cloud Chrome at 1180 × 757. The accessibility tree and screenshot showed the “Wixams 2D Vector Map fallback”; the visible page title remained “Wixams 2D”. Console diagnostics reported that Three.js could not create a WebGL context (`GL_VENDOR = Disabled`) and then mounted the interactive SVG fallback. This browser therefore did not run a 3D scene or walking route. It is a Cloud Chrome capability limitation, not evidence of a site-side walk result. Leave WebGL collision, camera motion and hardware performance acceptance open.

## Live desktop keyboard-only navigation follow-up · 31 December 2026, 22:29 UTC

On the deployed site in Chrome at an approximately 1212 × 886 visible browser surface, the shared Plot 129 route mounted SVG fallback even though its URL requested `dim=3d`. From the loaded deep link, Tab focused the Plot 476 shortcut and the next Tab focused the development picker. Visible focus outlines were present. With keyboard input, navigated Whole Town → Village 3 · Cromwell Place → Greenway View → Tilia Homes; five Tab stops reached the plot picker, where typeahead selected Plot 129 · The Wickmere. The detail card fit in the viewport and showed two bedrooms, unknown price and the publisher / illustrative-elevation caveat.

Browser Back returned to Tilia with no selected plot; Forward and reload restored the selected plot and breadcrumb. Home then Return in the focused location picker reset to Whole Town. No pointer was used to reach or operate the controls in this pass. This verifies desktop keyboard operation and visible focus in the SVG fallback. It does not verify physical touch, screen-reader behavior, mobile rendering, GPU WebGL, moving-camera motion or device timing. No geometry or property data changed.


## Live SVG mobile viewport check · 31 December 2026, 23:06 UTC

Used Chrome DevTools device emulation at 390 × 844 CSS pixels. The URL requested `dim=3d`, but the deployed page mounted the SVG fallback. From Whole Town, the accessible development picker navigated Village 3 · Cromwell Place → Greenway View → Tilia Homes. The plot picker selected Plot 129 · The Wickmere. Its detail card fit inside the viewport. Browser Back removed the plot selection while retaining Tilia; Forward and reload restored Plot 129 and its breadcrumb. Read-only page metrics reported viewport, document and body at 390 × 844, with no document overflow.

This was responsive layout emulation and selector-based navigation, not physical touch or screen-reader testing. The map label “Greenway View · Tilia” was visibly clipped at the left edge in the focused Tilia view, so the 390px label-legibility check is a failure. Keep N1 open and fix/recheck the label framing. No code or geometry changed in this review.


## N1 post-fix label review · 31 December 2026

Navigation browser workflow [run 30](https://github.com/cenzwong/wixams-3d/actions/runs/53053020370) completed successfully on the SVG label-guard commit. Its Playwright script exercised 390 × 844 and 1440 × 844 with forced SVG and SwiftShader WebGL, including the village/development route, Back, Forward, reload and Whole Town reset; it reported no page errors. This run checked route behavior, not rendered label bounds.

After Pages run [561](https://github.com/cenzwong/wixams-3d/actions/runs/53053369834) succeeded, the deployed source-plans route was reloaded in Cloud Chrome. At a 390px-wide DevTools responsive viewport, the SVG fallback showed Tilia and Plot 129 selected; the plot detail card fit, and the “Greenway View · Tilia” parcel label was fully hidden at the viewport edge rather than partially clipped. The picker and breadcrumb retained the complete location name. At the approximately 1180 × 734 desktop page viewport, the same label and Plot 129 card were readable. This is visual responsive emulation, not physical-touch acceptance.

The dim=3d Cloud Chrome session mounted SVG fallback, so this live visual check does not test hardware WebGL or walking. Physical touch, screen-reader semantics, GPU-specific rendering/performance and moving-camera collision review remain outstanding. N1/N2 stay open. No geometry or property evidence changed.


## Mobile budget panel and plot-card review · 31 December 2026

After Pages run [#565](https://github.com/cenzwong/wixams-3d/actions/runs/53056570672) deployed commit [5d81363](https://github.com/cenzwong/wixams-3d/commit/5d81363d279e278d4aa3a058f070296fbdd13dc1), reviewed the live source-plans route in Cloud Chrome DevTools at a 390 × 670 CSS-pixel responsive viewport. The URL requested `dim=3d`, but the page mounted SVG fallback. Tilia Homes · Greenway View · Tilia and Plot 129 · The Wickmere were selected.

With Budget & results expanded, the selected-plot detail card was hidden so it no longer covered the budget filters. The panel displayed a short explanation that plot details return when the panel closes. Its controls and evidence labels remained readable; the current DWH R6–R7 view stated that it had no verified internal areas and that reference estimates are opt-in. Closing Budget & results restored the Plot 129 card with its two-bedroom label and unknown-price state.

Navigation browser [run #32](https://github.com/cenzwong/wixams-3d/actions/runs/53056570584) passed its SVG/SwiftShader route checks and mobile hide/restore regression. Pages #565 passed data-check, tests, build and deployment. The live check is responsive emulation only; it does not establish physical touch, screen-reader use, or GPU-specific behavior. This UI change does not add plot area, tenure, price, or geometry evidence. N1/N2 and B1 remain open.


## Mobile budget keyboard and live review · 1 January 2027

The deployed source-plans route was opened in Chrome responsive emulation at 390 × 670 CSS pixels. The actual renderer was the SVG fallback despite the URL's `dim=3d` setting. With Tilia Homes · Greenway View · Tilia and Plot 129 selected, activating “Show matching plots” opened Budget & results, hid the plot card, and showed the restore cue. Closing the budget panel restored the same Plot 129 card. This live visual pass confirms the mobile layout and restoration behavior; the activation in this visual pass used the pointer.

Navigation browser [run #33](https://github.com/cenzwong/wixams-3d/actions/runs/53059340973) passed at 390 × 844 and 1440 × 844. Its 390 px SVG check focuses “Show matching plots” and presses Enter, then asserts that the panel opens, the card hides, the note exposes `role=status` and `aria-live=polite`, and keyboard focus moves to the open Budget & results summary. It also checks that closing the panel restores the card, and covers opening/closing the panel directly from its summary. Pages [run #568](https://github.com/cenzwong/wixams-3d/actions/runs/53059340952) passed the data check, full test suite, build and deployment.

This verifies responsive emulation and browser keyboard behavior. It does not verify a physical touch device or a screen reader. GPU WebGL and moving-camera acceptance remain separate.


## Budget result pagination keyboard review · 1 January 2027

Navigation browser [run #34](https://github.com/cenzwong/wixams-3d/actions/runs/53061837886) passed at 390 × 844 and 1440 × 844. In the mobile SVG check, clearing the plot-matching filter displayed more than 30 budget results. The test focused “Show more”, activated it with Enter and asserted focus remained on the replacement pagination control within the result list. The implementation focuses the newly created “Show more” button after each page; on the final page it focuses the first newly added result because no pagination control remains.

Pages [run #574](https://github.com/cenzwong/wixams-3d/actions/runs/53061837868) passed data-check, the full test suite, build and deployment. This verifies browser keyboard behavior only; screen-reader acceptance remains separate. No price or area evidence changed.


## Live SVG developer-picker and history check · 1 January 2027

In the deployed Cloud Chrome route, the actual renderer was exposed as “Wixams 2D Vector Map fallback.” From the Abbey Royal Gardens plot route, keyboard input on the development picker selected Taylor Wimpey · Cromwell Place, then Tilia Homes · Greenway View · Tilia. The hash changed to `place=parcel-cromwell-place-tw` and then `place=parcel-tilia-greenway-view`; the breadcrumb showed Greenway View. The Tilia plot picker exposed Plot 129 · The Wickmere and the grouped “Plots 130–138 · Hollingford House (9 Apartments)” record. Browser Back restored the Taylor Wimpey selection and Forward restored Tilia with the same breadcrumb and plot list.

This is a live desktop-browser SVG keyboard/history check, not a complete town-to-village walk-through. It does not establish WebGL/GPU rendering, physical touch, screen-reader behavior or moving-camera performance. No plan geometry changed. Verified destination: [Tilia Homes · Greenway View · Tilia](https://cenzwong.github.io/wixams-3d/#cv=source-plans&dim=2d&fallback=svg&place=parcel-tilia-greenway-view&proposed=1&fences=0).


## Live `dim=3d` route check · 1 January 2027

Opened the deployed Tilia route with `dim=3d`: [exact route](https://cenzwong.github.io/wixams-3d/#cv=source-plans&dim=3d&place=parcel-tilia-greenway-view&proposed=1&fences=0). The accessibility tree identified the stage as “Wixams 2D Vector Map fallback” and the heading as “Wixams 2D”; no 3D walk controls appeared. This Cloud Chrome check confirms that the URL request alone does not establish a WebGL renderer or walking session. It is specific to this browser and does not establish physical-device or hardware GPU behavior. Keep N2 open for a real WebGL walk and moving-camera check.
