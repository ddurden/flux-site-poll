# Next Steps to Deploy Your Poll

## Immediate Actions (Deploy in 30 minutes)

### 1. Deploy the Backend
Follow **DEPLOYMENT_GUIDE.md** or the detailed **apps-script/README.md**:

```
1. Create Google Sheet
2. Add apps-script/Code.gs to Apps Script
3. Set POLL_PASSCODE and ADMIN_KEY in Script Properties
4. Run setup() function
5. Deploy as web app
6. Copy the deployment URL
```

### 2. Update Frontend Config
Edit `config.js` and replace this line:
```javascript
API_URL: "YOUR_APPS_SCRIPT_WEB_APP_URL_HERE",
```

With your actual Apps Script URL from step 1.

### 3. Deploy to GitHub Pages

**If this is already a Git repo:**
```bash
git add .
git commit -m "Add flux site poll"
git push origin main

# Then enable Pages in repo Settings → Pages
```

**If not yet a repo:**
```bash
git init
git add .
git commit -m "Initial commit: Flux site poll"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main

# Enable Pages in repo Settings → Pages
```

### 4. Test It
Visit: `https://YOUR_USERNAME.github.io/YOUR_REPO/`

### 5. Share with Colleagues
Send the URL and passcode (in separate messages for security).

---

## Optional Improvements (Do Later)

### Complete the ICOS Data (~30 minutes)

The current dataset has only 20 ICOS stations out of ~60+ expected.

**Option A: Manual Query**
1. Visit https://meta.icos-cp.eu/sparql
2. Run the query from `tools/fetch_icos_data.py`
3. Download results as JSON
4. Parse and add to `sites.json`

**Option B: Station Pages**
1. Browse https://www.icos-cp.eu/observations/carbon-portal/stations
2. Visit each Class 1 and Class 2 ecosystem station page
3. Extract: ID, name, coordinates, ecosystem type, climate data
4. Add to `sites.json`

After updating `sites.json`:
```bash
git add sites.json DATA_NOTES.md
git commit -m "Complete ICOS station data"
git push origin main
```

### Find FR-Bil Coordinates
1. Visit https://meta.icos-cp.eu/resources/stations/ES_FR-Bil
2. Or search for "Bilos ICOS station coordinates"
3. Update in `sites.json`:
   ```json
   {
     "id": "FR-Bil",
     "lat": XX.XXXXX,
     "lon": X.XXXXX,
     ...
   }
   ```

### Verify NEON Metadata
When you have network access to AmeriFlux:
1. Visit https://ameriflux.lbl.gov/sites/siteinfo/US-xAB (for example)
2. Compare MAT, MAP, IGBP values with `sites.json`
3. Update any discrepancies
4. Document in `DATA_NOTES.md`

---

## Customization Ideas

### Change IGBP Colors
Edit CSS variables in `index.html` (search for `:root`):
```css
--igbp-enf: #1b5e20;  /* Your color here */
```

### Add More Rating Levels
Current: Low (1), Medium (2), High (3)

To add "Very High (4)":
1. Add button in `index.html` (search for `rating-buttons`)
2. Update validation in `Code.gs` (search for `rating !== 1 && rating !== 2 && rating !== 3`)
3. Update aggregation to include `c4` count

### Allow Comments per Site
1. Add `comment` column to Google Sheet
2. Add textarea to site cards in `index.html`
3. Update `handleVote()` in `Code.gs` to accept comments
4. Update export to include comments

### Domain-Restrict the Poll
For higher security (internal-only poll):
1. In Apps Script deployment: Set "Who has access" to "Anyone within [your organization]"
2. Voters must be signed into Google (your domain)
3. Optionally use `Session.getActiveUser().getEmail()` instead of typed name

---

## Monitoring and Maintenance

### Check Participation
1. Open your Google Sheet
2. Count unique `voter_id` values in the Votes sheet
3. Or use the admin export to get a CSV

### Export Results
1. Visit poll URL with `#admin`: `https://.../#admin`
2. Enter admin key
3. Download CSV

### Archive Data
Before starting a new poll or resetting:
1. Export CSV via admin panel
2. Or: File → Make a copy of the Google Sheet
3. Store with date label for records

### Update Deployment
**Backend changes:**
```
1. Edit in Apps Script
2. Save
3. Deploy → Manage deployments → Edit
4. Version: New version → Deploy
```

**Frontend changes:**
```bash
git add .
git commit -m "Description of changes"
git push origin main
```

---

## Troubleshooting Resources

| Issue | See |
|-------|-----|
| Backend setup | `apps-script/README.md` |
| Frontend issues | `README.md` |
| Data gaps | `DATA_NOTES.md` |
| Quick reference | `DEPLOYMENT_GUIDE.md` |

**Check logs:**
- Frontend errors: Browser console (F12 → Console)
- Backend errors: Apps Script → View → Executions

---

## Files Overview

```
.
├── index.html              Main poll interface
├── sites.json              Site data (45 NEON + 20 ICOS)
├── config.js               API URL and settings (update this!)
├── config.example.js       Template (don't edit)
├── apps-script/
│   ├── Code.gs            Backend (paste into Apps Script)
│   └── README.md          Backend deployment guide
├── tools/
│   └── fetch_icos_data.py Script to fetch ICOS data
├── README.md              Full documentation
├── DEPLOYMENT_GUIDE.md    Quick start (30 min)
├── DATA_NOTES.md          Data gaps and issues
└── NEXT_STEPS.md          This file
```

---

## Support

If you encounter issues:
1. Check the troubleshooting section in relevant README
2. Inspect browser console (F12) for client errors
3. Check Apps Script Executions log for server errors
4. Verify passcode and admin key are set correctly
5. Test the backend URL directly in browser

---

## Success Metrics

Poll is working when:
- [x] You can load the page and enter name + passcode
- [x] Clicking rating buttons shows "Saved" status
- [x] Refreshing the page restores your ratings
- [x] Opening in incognito as different user shows separate ratings
- [x] Aggregated results update (average, count, distribution bar)
- [x] Map shows site markers and clicking scrolls to site card
- [x] Admin export downloads a CSV with all votes

Happy polling! 🎉
