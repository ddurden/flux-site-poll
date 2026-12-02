# Site Data Notes

## Data Completeness Status (2026-11-12)

### ICOS Stations

**Issue:** The ICOS station list is incomplete (20 of ~60+ expected ecosystem stations).

**Cause:** The ICOS Carbon Portal SPARQL endpoint query returned 0 results when attempted. This may be due to:
- Network access restrictions from the current environment
- Changes to the SPARQL endpoint schema or URL
- Query syntax issues

**Current state:** Using the 20 ICOS stations provided in the spec CSV as a fallback:
- BE-Bra, BE-Lon, BE-Maa (Belgium)
- CH-Cha, CH-Dav, CH-Oe2 (Switzerland)
- DE-Gri, DE-HoH, DE-Kli, DE-Tha (Germany)
- FI-Hyy (Finland)
- FR-Bil, FR-Fon, FR-Gri, FR-Hes, FR-Pue (France)
- IT-Col (Italy)
- SE-Deg, SE-Sto, SE-Svb (Sweden)

**Action needed:** Manually complete the ICOS list by:
1. Visiting https://meta.icos-cp.eu/sparql and running the SPARQL query from `tools/fetch_icos_data.py`
2. Or browsing https://www.icos-cp.eu/observations/carbon-portal/stations and extracting ecosystem station data
3. Update `sites.json` with Class 1 and Class 2 ecosystem stations (optionally Associated)

### Missing or Incomplete Fields

#### FR-Bil (Bilos, France)
- **Missing:** lat, lon
- **Status:** No coordinates in spec CSV
- **Impact:** Site will appear in list but not on map (marked "not mapped")
- **Source needed:** ICOS station page https://meta.icos-cp.eu/resources/stations/ES_FR-Bil

#### Köppen Classifications
The following sites have blank Köppen class in the current data:
- CH-Cha, CH-Dav (Switzerland)
- FR-Bil, FR-Fon, FR-Gri, FR-Hes (France)
- IT-Col (Italy)
- SE-Deg, SE-Sto (Sweden)

**Note:** ICOS does not always publish Köppen classifications. These blanks are intentional and display as "—" in the UI.

#### Mean Annual Precipitation (MAP)
- US-xPU (NEON): No MAP value in AmeriFlux data (confirmed expected blank)
- FR-Hes (ICOS): Missing MAP

### NEON Metadata

All 45 NEON terrestrial sites (US-x?? IDs) are included. Puerto Rico sites (PR-xGU, PR-xLA) are excluded per spec.

**Verification status:** Not verified against AmeriFlux site pages due to network access.
The following sites were noted in the spec as potentially having IGBP from PhenoCam supplement rather than AmeriFlux:
- US-xBN, US-xDJ, US-xSB, US-xSP, US-xTR, US-xRM, US-xDC

**Known oddity:** US-xST and US-xTR have identical MAT/MAP values (4.8°C, 797.56 mm) per AmeriFlux.

### Summary

| Network | Sites in data | Expected | Complete? |
|---------|--------------|----------|-----------|
| NEON    | 45           | 45       | ✓         |
| ICOS    | 20           | ~60+     | ✗         |
| **Total** | **65**     | **~105** | **Partial** |

### Fields with Gaps

- **Coordinates:** 1 site (FR-Bil)
- **Köppen class:** 8 sites (ICOS, intentionally blank where not published)
- **MAP:** 2 sites (US-xPU expected, FR-Hes gap)
- **IGBP:** All sites have values (may need verification for some NEON sites)

## Recommendations

1. **High priority:** Complete the ICOS station list by manually querying the ICOS Carbon Portal or using the SPARQL endpoint from a different network environment
2. **Medium priority:** Find coordinates for FR-Bil or mark it as unmappable
3. **Low priority:** Verify NEON IGBP codes against AmeriFlux when the network is reachable

## Data Sources

- **NEON metadata:** AmeriFlux site pages (https://ameriflux.lbl.gov/sites/siteinfo/\<ID\>)
- **NEON coordinates and some IGBP:** PhenoCam v3 supplement (Young et al., ESSD preprint, Table S1)
- **ICOS metadata:** ICOS Carbon Portal station pages (https://meta.icos-cp.eu/resources/stations/ES_\<ID\>)
- **ICOS intended source:** SPARQL endpoint https://meta.icos-cp.eu/sparql (currently not accessible)
