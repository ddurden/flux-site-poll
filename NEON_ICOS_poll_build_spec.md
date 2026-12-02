# Build spec: NEON + ICOS flux-site priority poll (GitHub Pages + Google Sheet)

You (Claude Code) are building a small static web app plus a Google Apps Script backend. Read this whole file first, then build it. Ask me only if something below is genuinely ambiguous. Do not put any secret (GitHub token, Anthropic API key, Google credentials) in files that are served publicly.

## 1. Goal

A shareable poll where colleagues rate eddy-covariance flux sites as **Low (1)**, **Medium (2)** or **High (3)** priority. The page is hosted on GitHub Pages (`https://<user>.github.io/<repo>/`). Votes are stored in a Google Sheet through a Google Apps Script web app. Colleagues need no accounts on GitHub, Claude or anything else beyond what is described under Identity.

Sites in scope:
- All NEON terrestrial sites in AmeriFlux (IDs `US-x??`, 45 sites). Puerto Rico NEON sites (`PR-xGU`, `PR-xLA`) are excluded because they do not use the `US-x` prefix.
- ICOS ecosystem stations (see section 3, currently a partial list that you must complete).

## 2. Architecture

```
repo/
  index.html          single-page app (no build step; vanilla JS, optional CDN libs)
  sites.json          site list + metadata (generated from section 3 data)
  config.js           window.POLL_CONFIG = { API_URL: "...", POLL_TITLE: "..." }  (no secrets)
  apps-script/
    Code.gs           Google Apps Script backend
    README.md         deploy steps (section 7)
  tools/
    build_sites.py    optional: regenerates sites.json from CSV / external sources
  README.md
```

- Frontend: static files only, deployable to GitHub Pages from the `main` branch root (or `/docs`).
- Backend: Apps Script web app bound to a Google Sheet. No other server.
- Frontend talks to the backend with `fetch`. To avoid CORS preflight problems with Apps Script, send POST bodies as `Content-Type: text/plain;charset=utf-8` containing JSON, and use `redirect: "follow"`. GET requests use query strings.

## 3. Site data

### 3.1 Fields
`id, network, name, igbp, koppen, mat_c, map_mm, lat, lon`

- `network`: `NEON` or `ICOS`.
- `igbp`: IGBP class code (ENF, EBF, DBF, MF, CSH, OSH, SAV, GRA, CRO, WET, CVM, etc.).
- `koppen`: Köppen–Geiger class (e.g. Cfa, Dfb, ET). Blank = not retrieved.
- `mat_c`: mean annual air temperature, °C. `map_mm`: mean annual precipitation, mm. Blank = not retrieved.
- NEON metadata came from AmeriFlux site pages; coordinates and some IGBP values came from the PhenoCam v3 supplement (Young et al., ESSD preprint, Table S1). ICOS metadata came from ICOS Carbon Portal station pages (`https://meta.icos-cp.eu/resources/stations/ES_<ID>`); "Main ecosystem" is used as the IGBP class.

### 3.2 Data (CSV)

```csv
id,network,name,igbp,koppen,mat_c,map_mm,lat,lon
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
US-xGR,NEON,"Great Smoky Mountains NP, Twin Creeks (GRSM)",DBF,Cfa,13.1,1375,35.689,-83.502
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
US-xRM,NEON,"Rocky Mountain NP, CASTNET (RMNP)",ENF,Dfc,2.9,730.59,40.276,-105.546
US-xRN,NEON,Oak Ridge National Lab (ORNL),DBF,Cfa,14.4,1340.32,35.964,-84.283
US-xSB,NEON,Ordway-Swisher Biological Station (OSBS),ENF,Cfa,20.9,1302.09,29.689,-81.993
US-xSC,NEON,Smithsonian Conservation Biology Institute (SCBI),DBF,Cfa,11.6,1125.5,38.893,-78.14
US-xSE,NEON,Smithsonian Environmental Research Center (SERC),DBF,Cfa,13.6,1074.65,38.89,-76.56
US-xSJ,NEON,San Joaquin Experimental Range (SJER),SAV,Csa,16.4,539.62,37.109,-119.732
US-xSL,NEON,"North Sterling, CO (STER)",CRO,Bsk,9.7,432.67,40.462,-103.029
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
SE-Svb,ICOS,Svartberget,ENF,Dfc,1.8,614,64.25611,19.7745
```

### 3.3 Known data issues you must handle (task 1 of the build)
1. **The ICOS list is incomplete.** It has only 20 stations. Complete it with all ICOS ecosystem stations (class 1, class 2, and optionally Associated; make that a config flag defaulting to class 1 + 2). Source: the ICOS Carbon Portal SPARQL endpoint `https://meta.icos-cp.eu/sparql` (stations, coordinates, class, ecosystem type, climate zone, mean annual temperature and precipitation), or the station pages `https://meta.icos-cp.eu/resources/stations/ES_<ID>`. Cache what you download in `tools/cache/` and write the merged result to `sites.json`.
2. Fill blank `koppen`, `mat_c`, `map_mm`, `lat`, `lon` values where a source has them. Where ICOS does not publish a Köppen class, leave blank and show "—" (do not invent values).
3. **Verify the NEON metadata against the AmeriFlux site pages** (`https://ameriflux.lbl.gov/sites/siteinfo/<ID>`) where the network is reachable, and report any value that differs. Known oddities: `US-xST` and `US-xTR` carry identical MAT/MAP on AmeriFlux; `US-xPU` has no MAP on AmeriFlux. IGBP for `US-xBN`, `US-xDJ`, `US-xSB`, `US-xSP`, `US-xTR`, `US-xRM`, `US-xDC` was taken from the PhenoCam supplement rather than the AmeriFlux page; confirm.
4. `FR-Bil` has no coordinates; look them up or keep it unmapped.
5. Write a `DATA_NOTES.md` listing every site and field that is still missing or was changed, with the source used.

## 4. Frontend requirements (`index.html`)

- Single file plus `sites.json` and `config.js`. No bundler. Vanilla JS. Libraries from a CDN are allowed; pin exact versions.
- Layout: two columns on desktop (site list on the left, sticky sidebar on the right), single column on mobile with the map above the list. Respect light/dark mode with CSS variables and `prefers-color-scheme`. Include `<meta name="viewport" ...>`.
- **Site cards** show: ID, name, network chip, IGBP chip with its color dot, Köppen, MAT (°C), MAP (mm), and three buttons: `Low (1)`, `Medium (2)`, `High (3)`. Clicking the selected button clears it. Show the group average, vote count and a Low/Medium/High distribution bar per site once results load.
- **Controls:** text search (ID or name), network filter (All / NEON / ICOS), IGBP filter, sort (Site ID / Average priority / Unrated by me first), and a counter "N of M rated by you · P participants".
- **Map (sidebar):** Leaflet with OpenStreetMap tiles (include the required attribution), circle markers colored by IGBP, fit bounds to all mapped sites. Network is shown by marker outline (NEON plain, ICOS dark outline). Marker popup: ID, name, IGBP, and the user's current rating. Clicking a marker scrolls to and highlights that site's card. The IGBP legend doubles as a filter; filtered-out markers are dimmed. Sites without coordinates appear in the list with a "not mapped" chip.
- IGBP color palette (colorblind-checked if you can; adjust if needed): ENF `#1b5e20`, EBF `#00897b`, DBF `#8bc34a`, MF `#827717`, CSH `#a1887f`, OSH `#ef6c00`, SAV `#fdd835`, GRA `#c0ca33`, CRO `#8e24aa`, WET `#1e88e5`, CVM `#e91e63`. Also draw IGBP classes that are not in this list with a neutral gray.
- Use typographic apostrophes and quotes in visible text.

### Identity and edit-your-votes
- On first visit, ask for **name or email** (one field, required) and a **passcode** (shared secret, see section 6). Store both in `localStorage` (wrapped in try/catch) so the person is not asked again; provide a "Not you? Switch user" link.
- A voter ID is the lowercased, trimmed name or email. Voting again with the same ID overwrites that voter's earlier rating for the site; there is no separate "submit" step.
- Votes save automatically on each click (debounced ~300 ms), with a small status indicator: "Saved", "Saving…", "Couldn't save, retrying". Retry failed saves with backoff and keep unsent changes in `localStorage`.
- On load, fetch the voter's existing ratings so they can continue where they left off.

### Results visibility
- Show group averages and counts to all participants (config flag `SHOW_RESULTS_TO_VOTERS`, default true). Never show other people's individual votes in the page.
- Refresh results every 30 s while the tab is visible.
- Add a "Download results (CSV)" button only for the owner. The owner view is activated by a separate **admin key** entered in a hidden field on a `#admin` hash route; the key is checked by the server, never hard-coded in the page.

## 5. Backend requirements (`apps-script/Code.gs`)

Google Apps Script bound to a Google Sheet. Deploy as a Web app: execute as **Me**, access **Anyone** (or "Anyone within <your domain>" if the organization allows it; document both).

### Sheet layout
- Sheet `Votes` (long format, one row per voter per site): `updated_at (ISO), voter_id, display_name, site_id, rating`
- Sheet `Config` (optional): rows for non-secret settings.
- Store secrets in **Script Properties**, not in cells or in code: `POLL_PASSCODE`, `ADMIN_KEY`.

### Endpoints
All responses are JSON. Use `ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON)`.

- `GET ?action=results&passcode=...` returns `{ ok, sites: { "<id>": { n, avg, c1, c2, c3 } }, participants }`. Aggregate on the server; never return per-voter rows here.
- `GET ?action=mine&voter=...&passcode=...` returns `{ ok, ratings: { "<id>": 1|2|3 } }` for that voter.
- `POST` (text/plain JSON body) `{ action: "vote", passcode, voter, name, ratings: { "<id>": 1|2|3|null } }` upserts the supplied ratings (`null` deletes). Validate: passcode correct; `voter` 3 to 120 chars; every site ID must exist in an allow-list (`SITE_IDS` constant, or read from a `Sites` sheet); ratings must be 1, 2, 3 or null; reject bodies over ~50 KB.
- `GET ?action=export&admin=...` returns the full long-format rows (admin only).
- Use `LockService.getScriptLock()` around writes so concurrent votes do not corrupt the sheet. Use a map of existing rows for upserts instead of rewriting the whole sheet.
- Return clear error codes (`bad_passcode`, `bad_input`, `locked`, `server_error`) and never include stack traces.
- Light rate limiting: reject more than ~60 vote calls per voter per minute (use `CacheService`).

## 6. Security and privacy notes

- GitHub Pages is public. The passcode only discourages casual voting; it is visible to anyone who has it and to anyone who reads the page's network calls, so treat it as a soft gate and document that. For stronger control, deploy the Apps Script web app restricted to the organization's Google domain (then voters must be signed into Google) and read the voter's Google identity server-side with `Session.getActiveUser().getEmail()` instead of trusting the typed name.
- Do not commit the web-app URL if it is a private/restricted deployment; read it from `config.js` that is git-ignored, with `config.example.js` committed.
- Do not log or store IP addresses. State on the page what is collected (voter name/email, ratings, timestamps) and who can see it.
- No analytics, no third-party trackers. The only third-party requests are the CDN scripts and map tiles.

## 7. Deploy steps to write into `README.md` and `apps-script/README.md`

1. Create a Google Sheet. In **Extensions → Apps Script** paste `Code.gs`.
2. In **Project Settings → Script Properties** add `POLL_PASSCODE` and `ADMIN_KEY`.
3. Run `setup()` once (creates the sheets, authorizes the script).
4. **Deploy → New deployment → Web app**, execute as Me, access as decided in section 5. Copy the `/exec` URL.
5. Put the URL into `config.js` as `API_URL`.
6. Push the repo to GitHub. In **Settings → Pages**, choose the `main` branch, root folder. The site appears at `https://<user>.github.io/<repo>/`.
7. Share the link and the passcode with colleagues (separately).
8. To change the backend later, use **Deploy → Manage deployments → Edit → New version** so the URL stays the same.

## 8. Acceptance checklist

Verify each item and report results at the end (use a local static server such as `python -m http.server` and, if possible, a Playwright/Chromium script to exercise the page):

- [ ] `sites.json` has all 45 NEON sites and the completed ICOS list; `DATA_NOTES.md` lists gaps.
- [ ] Map shows every site with coordinates, colored by IGBP; legend filter, marker click and search all work together.
- [ ] A voter can rate, change, and clear a rating; reloading the page restores their ratings.
- [ ] Two different voters produce two rows per site in the sheet; the group average and counts match a hand calculation.
- [ ] Wrong passcode is rejected; invalid site IDs and ratings are rejected; the page shows a clear message.
- [ ] Mobile layout works at 375 px wide; dark mode is readable.
- [ ] No secrets in the repo (`git grep` for the passcode, admin key and any token).
- [ ] `README.md` lets a non-developer deploy it in under 30 minutes.

## 9. Out of scope (do not build unless asked)
User accounts beyond name/email, email notifications, per-voter comments, other flux networks, and any use of an LLM API in the page.

## 10. Working style
Work in small steps, run the app locally, and show me a short summary of what you built and any assumptions at the end. If you cannot reach AmeriFlux or ICOS from your environment, say so and fall back to the data in section 3.2 rather than guessing values.
