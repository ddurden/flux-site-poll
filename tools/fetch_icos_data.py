#!/usr/bin/env python3
"""
Fetch ICOS ecosystem station data from the Carbon Portal SPARQL endpoint.
Completes the ICOS station list and fills in missing metadata.
"""

import json
import csv
import requests
from pathlib import Path
from typing import Dict, List, Optional

CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# ICOS Carbon Portal SPARQL endpoint
SPARQL_ENDPOINT = "https://meta.icos-cp.eu/sparql"

# SPARQL query to get all ICOS ecosystem stations (Class 1, Class 2, and Associated)
SPARQL_QUERY = """
PREFIX cpmeta: <http://meta.icos-cp.eu/ontologies/cpmeta/>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT DISTINCT ?stationId ?name ?lat ?lon ?stationClass ?ecosystemType ?climate ?mat ?map
WHERE {
  ?station cpmeta:hasStationId ?stationId .
  ?station cpmeta:hasName ?name .
  ?station cpmeta:hasStationClass ?stationClass .

  # Ecosystem stations only
  ?station a cpmeta:ES .

  # Location
  ?station cpmeta:hasSpatialCoverage ?location .
  ?location cpmeta:hasLatitude ?lat .
  ?location cpmeta:hasLongitude ?lon .

  # Optional metadata
  OPTIONAL {
    ?station cpmeta:hasEcosystemType ?ecosystemType .
  }
  OPTIONAL {
    ?station cpmeta:hasClimateZone ?climate .
  }
  OPTIONAL {
    ?station cpmeta:hasMeanAnnualTemp ?mat .
  }
  OPTIONAL {
    ?station cpmeta:hasMeanAnnualPrecip ?map .
  }

  # Filter for Class 1, Class 2, and Associated
  FILTER(CONTAINS(STR(?stationClass), "Class1") ||
         CONTAINS(STR(?stationClass), "Class2") ||
         CONTAINS(STR(?stationClass), "Associated"))
}
ORDER BY ?stationId
"""

# Mapping from ICOS ecosystem types to IGBP codes
ICOS_ECOSYSTEM_TO_IGBP = {
    "Evergreen needleleaf forest": "ENF",
    "Evergreen Needleleaf Forest": "ENF",
    "Evergreen broadleaf forest": "EBF",
    "Deciduous broadleaf forest": "DBF",
    "Mixed forest": "MF",
    "Closed shrubland": "CSH",
    "Open shrubland": "OSH",
    "Woody savanna": "SAV",
    "Savanna": "SAV",
    "Grassland": "GRA",
    "Cropland": "CRO",
    "Wetland": "WET",
    "Urban": "URB",
}

def query_icos_stations(include_associated: bool = False) -> List[Dict]:
    """Query ICOS Carbon Portal for ecosystem stations."""
    cache_file = CACHE_DIR / "icos_stations_raw.json"

    # Check cache first
    if cache_file.exists():
        print(f"Loading cached ICOS data from {cache_file}")
        with open(cache_file) as f:
            return json.load(f)

    print("Querying ICOS Carbon Portal SPARQL endpoint...")
    try:
        response = requests.post(
            SPARQL_ENDPOINT,
            data={"query": SPARQL_QUERY},
            headers={"Accept": "application/json"},
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        results = data.get("results", {}).get("bindings", [])

        # Cache the raw response
        with open(cache_file, "w") as f:
            json.dump(results, f, indent=2)

        print(f"Retrieved {len(results)} ICOS stations")
        return results

    except requests.RequestException as e:
        print(f"Error querying ICOS: {e}")
        return []

def parse_icos_station(raw: Dict) -> Dict:
    """Parse a raw SPARQL result into our site format."""
    station_id = raw["stationId"]["value"]

    # Extract ecosystem type and map to IGBP
    ecosystem_type = raw.get("ecosystemType", {}).get("value", "")
    igbp = ICOS_ECOSYSTEM_TO_IGBP.get(ecosystem_type, "")

    # Extract climate zone (might be a Köppen class or description)
    climate = raw.get("climate", {}).get("value", "")
    # ICOS often provides descriptive names, not Köppen codes
    # We'll leave this blank if it's not a Köppen code
    koppen = ""
    if climate and len(climate) <= 5 and climate[0].isupper():
        koppen = climate

    return {
        "id": station_id,
        "network": "ICOS",
        "name": raw["name"]["value"],
        "igbp": igbp,
        "koppen": koppen,
        "mat_c": raw.get("mat", {}).get("value", ""),
        "map_mm": raw.get("map", {}).get("value", ""),
        "lat": float(raw["lat"]["value"]),
        "lon": float(raw["lon"]["value"]),
    }

def load_existing_csv() -> List[Dict]:
    """Load the existing CSV data from the spec."""
    csv_data = """id,network,name,igbp,koppen,mat_c,map_mm,lat,lon
US-xAB,NEON,Abby Road (ABBY),ENF,Csb,10,2450.59,45.762,-122.33
US-xAE,NEON,Klemme Range Research Station (OAES),GRA,Cfa,15.5,778.85,35.411,-99.059
US-xBA,NEON,Barrow Environmental Observatory (BARR),WET,ET,-12,110,71.282,-156.619
US-xBL,NEON,Blandy Experimental Farm (BLAN),DBF,Cfa,12.1,982.55,39.06,-78.072
US-xBN,NEON,Caribou Creek - Poker Flats Watershed (BONA),ENF,Dwc,-2,275,65.154,-147.503
US-xBR,NEON,Bartlett Experimental Forest (BART),DBF,Dfb,5.6,1246,44.064,-71.287
US-xCL,NEON,LBJ National Grassland (CLBJ),GRA,Cfa,17.5,925.61,33.401,-97.57
US-xCP,NEON,Central Plains Experimental Range (CPER),GRA,Bsk,8.6,320,40.816,-104.746
US-xDC,NEON,Dakota Coteau Field School (DCFS),GRA,Dfb,4.9,489.74,47.162,-99.107
US-xDJ,NEON,Delta Junction (DEJU),ENF,Dfc,-2,300,63.881,-145.751
US-xDL,NEON,Dead Lake (DELA),MF,Cfa,17.6,1372,32.542,-87.804
US-xDS,NEON,Disney Wilderness Preserve (DSNY),CVM,Cfa,22.5,1216.09,28.125,-81.436
US-xGR,NEON,Great Smoky Mountains NP, Twin Creeks (GRSM),DBF,Cfa,13.1,1375,35.689,-83.502
US-xHA,NEON,Harvard Forest (HARV),DBF,Dfb,6.62,1071,42.537,-72.173
US-xHE,NEON,Healy (HEAL),OSH,ET,-4,320,63.876,-149.213
US-xJE,NEON,Jones Ecological Research Center (JERC),ENF,Cfa,19.2,1307.97,31.195,-84.469
US-xJR,NEON,Jornada LTER (JORN),OSH,Bsk,15.7,271.33,32.591,-106.843
US-xKA,NEON,Konza Prairie - Relocatable (KONA),GRA,Cfa,12.7,850.63,39.11,-96.613
US-xKZ,NEON,Konza Prairie Biological Station (KONZ),GRA,Cfa,12.4,870.38,39.101,-96.563
US-xLE,NEON,Lenoir Landing (LENO),DBF,Cfa,18.1,1386.24,31.854,-88.161
US-xMB,NEON,Moab (MOAB),OSH,Bsk,10.1,319.46,38.248,-109.388
US-xML,NEON,Mountain Lake Biological Station (MLBS),DBF,Dfb,8.8,1227.82,37.378,-80.525
US-xNG,NEON,Northern Great Plains Research Lab (NOGP),GRA,Dfb,5.9,456.51,46.77,-100.915
US-xNQ,NEON,Onaqui-Ault (ONAQ),OSH,Dfb,9,288.31,40.178,-112.452
US-xNW,NEON,Niwot Ridge Mountain Research Station (NIWO),ENF,Dfc,0.3,1004.54,40.054,-105.582
US-xPU,NEON,Pu'u Maka'ala Natural Area Reserve (PUUM),EBF,Cfb,13,,19.553,-155.317
US-xRM,NEON,Rocky Mountain NP, CASTNET (RMNP),ENF,Dfc,2.9,730.59,40.276,-105.546
US-xRN,NEON,Oak Ridge National Lab (ORNL),DBF,Cfa,14.4,1340.32,35.964,-84.283
US-xSB,NEON,Ordway-Swisher Biological Station (OSBS),ENF,Cfa,20.9,1302.09,29.689,-81.993
US-xSC,NEON,Smithsonian Conservation Biology Institute (SCBI),DBF,Cfa,11.6,1125.5,38.893,-78.14
US-xSE,NEON,Smithsonian Environmental Research Center (SERC),DBF,Cfa,13.6,1074.65,38.89,-76.56
US-xSJ,NEON,San Joaquin Experimental Range (SJER),SAV,Csa,16.4,539.62,37.109,-119.732
US-xSL,NEON,North Sterling, CO (STER),CRO,Bsk,9.7,432.67,40.462,-103.029
US-xSP,NEON,Soaproot Saddle (SOAP),ENF,Csa,13.4,900.35,37.033,-119.262
US-xSR,NEON,Santa Rita Experimental Range (SRER),OSH,Bsk,19.3,346,31.911,-110.836
US-xST,NEON,Steigerwaldt Land Services (STEI),DBF,Dfb,4.8,797.56,45.509,-89.586
US-xTA,NEON,Talladega National Forest (TALL),ENF,Cfa,17.2,1382.68,32.951,-87.393
US-xTE,NEON,Lower Teakettle (TEAK),ENF,Csa,8,1222.5,37.006,-119.006
US-xTL,NEON,Toolik (TOOL),WET,ET,-4,331,68.661,-149.371
US-xTR,NEON,Treehaven (TREE),DBF,Dfb,4.8,797.56,45.494,-89.586
US-xUK,NEON,University of Kansas Field Station (UKFS),DBF,Cfa,12.7,990.63,39.04,-95.192
US-xUN,NEON,Univ. of Notre Dame Environmental Research Center (UNDE),MF,Dfb,4.3,802.3,46.234,-89.537
US-xWD,NEON,Woodworth (WOOD),GRA,Dfb,4.9,493.76,47.128,-99.241
US-xWR,NEON,Wind River Experimental Forest (WREF),ENF,Csb,9.2,2225.01,45.821,-121.952
US-xYE,NEON,Yellowstone Northern Range - Frog Rock (YELL),ENF,Dfc,3.4,493.44,44.954,-110.539
BE-Bra,ICOS,Brasschaat,ENF,Cfb,10.5,920.7,51.30761,4.51984
BE-Lon,ICOS,Lonzée,CRO,Cfb,10.2,742.6,50.55162,4.746234
BE-Maa,ICOS,Maasmechelen,CSH,Cfb,10.3,839.1,50.97987,5.631851
CH-Cha,ICOS,Chamau,GRA,,9.5,1136,47.21022,8.410444
CH-Dav,ICOS,Davos,ENF,,4.1,833,46.81533,9.85591
CH-Oe2,ICOS,Oensingen crop,CRO,Cfb,9.8,1155,47.286415,7.73375
DE-Gri,ICOS,Grillenburg,GRA,Dfb,8.6,,50.950005,13.512533
DE-HoH,ICOS,Hohes Holz,DBF,Cfb,9.1,563,52.08656,11.22235
DE-Kli,ICOS,Klingenberg,CRO,Dfb,8.2,,50.893044,13.5223
DE-Tha,ICOS,Tharandt,ENF,Cfb,8.1,,50.962597,13.565333
FI-Hyy,ICOS,Hyytiälä,ENF,Dfc,3.5,711,61.84741,24.29477
FR-Bil,ICOS,Bilos,ENF,,12.9,,,
FR-Fon,ICOS,Fontainebleau-Barbeau,DBF,,11.44,678.99,48.476358,2.780096
FR-Gri,ICOS,Grignon,CRO,,11,597.38,48.84422,1.95191
FR-Hes,ICOS,Hesse,DBF,,10,,48.6741,7.06465
FR-Pue,ICOS,Puéchabon,EBF,Csa,13.3,924,43.7413,3.5957
IT-Col,ICOS,Collelongo,DBF,,6.3,1180,41.84936,13.58814
SE-Deg,ICOS,Degerö,WET,,1.2,523,64.182029,19.556539
SE-Sto,ICOS,Abisko-Stordalen,WET,,-0.1,332,68.35594,19.04521
SE-Svb,ICOS,Svartberget,ENF,Dfc,1.8,614,64.25611,19.7745"""

    reader = csv.DictReader(csv_data.strip().split('\n'))
    return list(reader)

def main():
    """Main function to fetch and merge site data."""
    print("=== Fetching ICOS ecosystem stations ===\n")

    # Query ICOS
    raw_icos = query_icos_stations()

    if raw_icos:
        icos_sites = [parse_icos_station(s) for s in raw_icos]
        print(f"\nParsed {len(icos_sites)} ICOS stations")

        # Save ICOS sites
        icos_cache = CACHE_DIR / "icos_stations_parsed.json"
        with open(icos_cache, "w") as f:
            json.dump(icos_sites, f, indent=2)
        print(f"Saved to {icos_cache}")
    else:
        print("\nFailed to fetch ICOS data from SPARQL endpoint")
        print("Falling back to partial list in spec...")
        icos_sites = []

    # Load existing CSV
    print("\n=== Loading existing site data ===")
    existing_sites = load_existing_csv()
    print(f"Loaded {len(existing_sites)} sites from spec CSV")

    # Merge: prefer ICOS fetched data for ICOS sites, keep NEON as-is
    merged = []
    existing_icos_ids = {s["id"] for s in existing_sites if s["network"] == "ICOS"}

    # Add all NEON sites
    for site in existing_sites:
        if site["network"] == "NEON":
            merged.append(site)

    # Add ICOS sites (fetched if available, otherwise from CSV)
    if icos_sites:
        # Use fetched data
        for site in icos_sites:
            merged.append(site)
        print(f"\nUsing {len(icos_sites)} ICOS stations from SPARQL query")
    else:
        # Fall back to CSV
        for site in existing_sites:
            if site["network"] == "ICOS":
                merged.append(site)
        print(f"\nUsing {len(existing_icos_ids)} ICOS stations from CSV (SPARQL failed)")

    # Save merged sites
    output_file = Path(__file__).parent.parent / "sites.json"
    with open(output_file, "w") as f:
        json.dump(merged, f, indent=2)

    print(f"\n=== Summary ===")
    print(f"Total sites: {len(merged)}")
    print(f"  NEON: {sum(1 for s in merged if s['network'] == 'NEON')}")
    print(f"  ICOS: {sum(1 for s in merged if s['network'] == 'ICOS')}")
    print(f"\nSaved to {output_file}")

if __name__ == "__main__":
    main()
