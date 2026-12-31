# Road endpoint review register

This register names every developer/masterplan road endpoint in the topology report that is more than 2.5 m from its nearest active vehicular road. These are geometric review candidates, not proven missing connections. A gap may be a valid cul-de-sac, private drive, parking court, phase boundary or a plan-registration error. Do not snap or extend geometry without an approved phase/layout sheet and independently checked alignment.

| Road ID | Endpoint | Gap (m) | Nearest active road | Review status |
| --- | --- | ---: | --- | --- |
| `rg-ph2-west` (unnamed) | start | 135.1 | `rg-north-loop` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg31b-alder-street` (Alder Street) | start | 57.2 | `wg31b-court-302-305` | Unclassified; approved phase and kerb/layout evidence needed |
| `tw2-sage-west` (Sage Road) | start | 52.1 | `Verde Avenue` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg32b-park-court` (unnamed) | end | 35.2 | `wg32b-east-park-road` | Unclassified; approved phase and kerb/layout evidence needed |
| `v32-sorrel-lane` (Sorrel Lane) | start | 33.8 | `v32-oregano-way` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg32b-terrace-court` (unnamed) | end | 31.3 | `wg32b-flats-court` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg31b-court-302-305` (unnamed) | end | 25.6 | `wg31b-alder-street` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg32b-mews-west` (unnamed) | end | 24.1 | `wg32b-west-perimeter` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg32b-flats-court` (unnamed) | end | 23.0 | `wg32b-south-loop` | Unclassified; approved phase and kerb/layout evidence needed |
| `v32-brookside-road` (Brookside Road) | start | 17.3 | `osm:residential` | Unclassified; approved phase and kerb/layout evidence needed |
| `v32-sorrel-lane` (Sorrel Lane) | end | 15.5 | `gv-north-loop` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg32b-north-cross-street` (unnamed) | end | 10.6 | `wg32b-west-perimeter` | Unclassified; approved phase and kerb/layout evidence needed |
| `rg-north-loop` (Royal Gardens North Loop) | end | 10.0 | `Fisherswood Road` | Unclassified; approved phase and kerb/layout evidence needed |
| `v32-lovage-drive` (Lovage Drive) | end | 9.9 | `gv-north-loop` | Unclassified; approved phase and kerb/layout evidence needed |
| `tc-boulevard` (Town Centre Boulevard (Proposed)) | start | 8.9 | `osm:tertiary` | Unclassified; approved phase and kerb/layout evidence needed |
| `mp25-station-approach` (Station Approach (Planned 2030)) | end | 8.3 | `osm:tertiary` | One shared closed-loop point; possible future junction, verify approved plan |
| `mp25-station-approach` (Station Approach (Planned 2030)) | start | 8.3 | `osm:tertiary` | One shared closed-loop point; possible future junction, verify approved plan |
| `gv-east-spine` (Greenway View Spine Road) | start | 7.4 | `v32-brookside-road` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg31b-parking-460-464` (unnamed) | end | 3.7 | `Rowan Road` | Unclassified; approved phase and kerb/layout evidence needed |
| `wg31b-court-404-409` (unnamed) | start | 3.3 | `Rowan Road` | Unclassified; approved phase and kerb/layout evidence needed |

**Coverage:** 20 endpoint rows across the >10 m and 2.5–10 m review bands. Station Approach contributes two report rows at the same XZ coordinate and is one candidate location, not two separate dead ends. The full coordinates and site-plan IDs remain in [`road-topology-report.md`](../road-topology-report.md) and its JSON source.

### Parcel 3.2 archived layout check

Reviewed the archived [Parcel 3.2 North layout, attachment b](https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735), drawing reference `BorBPC65/4/20 (a–d)`. Sheet B labels Sorrel Lane, Oregano Way, Lovage Drive, Parsley Lane, Thyme Walk, Elderflower Walk and Brookside Road and shows the internal street layout. Its source-to-world fit is 4.17 m RMSE; two held-out checks have 5.76 m RMSE (5.89 m and 5.62 m). The visible approval history does not improve that positional accuracy. This supports that the named layout is present, but is too coarse to resolve kerb clearances, the Greenway seam or sub-metre endpoint gaps. Keep related endpoints unclassified until matching, independently controlled road-edge evidence is available. The archive's plot schedule does not supply surveyed kerb coordinates.

**Next evidence:** approved phase/layout sheets with road edge or kerb geometry for each unresolved endpoint, plus independent alignment controls. Until then, retain all current road geometry.
