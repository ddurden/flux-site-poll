# NEON + ICOS Flux Site Priority Poll

A lightweight web application for collecting priority ratings on eddy-covariance flux sites. Participants rate sites as Low (1), Medium (2), or High (3) priority, and results are aggregated and displayed in real-time.

## Features

- **No accounts required** - voters only need a name/email and shared passcode
- **Real-time updates** - see aggregated results as colleagues vote
- **Interactive map** - visualize sites by location and IGBP classification
- **Mobile-friendly** - responsive design works on phones and tablets
- **Dark mode** - respects system theme preference
- **Secure** - passcode-protected with optional domain restrictions
- **Privacy-focused** - no tracking, no ads, minimal data collection

## Live Demo

Once deployed, the poll will be accessible at:
```
https://<your-github-username>.github.io/<repo-name>/
```

## Architecture

- **Frontend:** Static HTML + JavaScript (no build step)
  - Vanilla JS for simplicity and reliability
  - Leaflet for maps with OpenStreetMap tiles
  - Local storage for offline resilience
- **Backend:** Google Apps Script web app
  - Free, serverless backend
  - Data stored in Google Sheets
  - Handles authentication, rate limiting, and aggregation
- **Hosting:** GitHub Pages (free static hosting)

## Quick Start (30 minutes)

### 1. Deploy the Backend

Follow the detailed guide in [`apps-script/README.md`](apps-script/README.md):

1. Create a Google Sheet
2. Add the Apps Script code from `apps-script/Code.gs`
3. Set passcode and admin key in Script Properties
4. Run the `setup()` function
5. Deploy as a web app
6. Copy the deployment URL

### 2. Configure the Frontend

Edit `config.js`:

```javascript
window.POLL_CONFIG = {
  API_URL: "https://script.google.com/macros/s/AKfycby.../exec", // Your web app URL
  POLL_TITLE: "NEON + ICOS Flux Site Priority Poll",
  SHOW_RESULTS_TO_VOTERS: true,
  INCLUDE_ICOS_ASSOCIATED: false,
  RESULTS_REFRESH_INTERVAL: 30000, // 30 seconds
};
```

**Important:** If using domain-restricted deployment, add `config.js` to `.gitignore` and commit `config.example.js` instead.

### 3. Deploy to GitHub Pages

**Option A: From an existing repo**

```bash
# Make sure all files are committed
git add .
git commit -m "Add flux site poll"
git push origin main

# Enable GitHub Pages
# Go to: Settings → Pages
# Source: Deploy from a branch
# Branch: main, folder: / (root)
# Save
```

**Option B: Create a new repo**

```bash
# Initialize repo
git init
git add .
git commit -m "Initial commit: Flux site poll"

# Create repo on GitHub (via web UI or gh CLI)
# Then push:
git remote add origin https://github.com/<username>/<repo>.git
git branch -M main
git push -u origin main

# Enable GitHub Pages (see Option A)
```

Your poll will be live at `https://<username>.github.io/<repo>/` within a few minutes.

### 4. Share with Colleagues

Send them:
1. The poll URL
2. The passcode (separately, not in the same message)

Example message:
> Hi team,
>
> Please rate the flux sites for our analysis priority at: https://\<username\>.github.io/\<repo\>/
>
> I'll send the passcode separately.

## Testing Locally

Before deploying, you can test the poll locally:

```bash
# Simple HTTP server (Python 3)
python3 -m http.server 8000

# Or using Python 2
python -m SimpleHTTPServer 8000

# Or using Node.js
npx http-server -p 8000
```

Then visit: http://localhost:8000

## Site Data

The poll includes:
- **45 NEON sites** (all US-x?? terrestrial sites from AmeriFlux)
- **20 ICOS sites** (partial list - see DATA_NOTES.md for completion status)

Site metadata includes:
- Network (NEON/ICOS)
- Site name and ID
- IGBP class (ecosystem type)
- Köppen climate class
- Mean annual temperature (°C)
- Mean annual precipitation (mm)
- Coordinates (for mapping)

### Completing the ICOS Data

The current ICOS list is incomplete. To add missing stations:

1. Visit the [ICOS Carbon Portal SPARQL endpoint](https://meta.icos-cp.eu/sparql)
2. Run the query from `tools/fetch_icos_data.py`
3. Or manually browse [ICOS stations](https://www.icos-cp.eu/observations/carbon-portal/stations)
4. Update `sites.json` with Class 1 and Class 2 ecosystem stations
5. See `DATA_NOTES.md` for current gaps and known issues

## File Structure

```
.
├── index.html              # Single-page frontend application
├── sites.json              # Site data (generated from spec)
├── config.js               # Configuration (API URL, settings) - DO NOT COMMIT if restricted
├── config.example.js       # Example config file
├── DATA_NOTES.md          # Data completeness and known issues
├── README.md              # This file
├── apps-script/
│   ├── Code.gs            # Google Apps Script backend
│   └── README.md          # Backend deployment guide
└── tools/
    ├── fetch_icos_data.py # Script to fetch ICOS data
    └── cache/             # Cached API responses
```

## Configuration Options

### `config.js` Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `API_URL` | Google Apps Script web app URL | Required |
| `POLL_TITLE` | Title shown on the page | "NEON + ICOS Flux Site Priority Poll" |
| `SHOW_RESULTS_TO_VOTERS` | Show aggregated results to participants | `true` |
| `INCLUDE_ICOS_ASSOCIATED` | Include ICOS Associated stations (future) | `false` |
| `RESULTS_REFRESH_INTERVAL` | How often to refresh results (ms) | `30000` (30s) |

## Using the Poll

### For Voters

1. Visit the poll URL
2. Enter your name or email
3. Enter the passcode (shared by poll owner)
4. Click on Low/Medium/High for each site you want to rate
5. Ratings save automatically
6. Click a rating again to clear it
7. See aggregated results in real-time (if enabled)
8. Click markers on the map to jump to sites

### For the Poll Owner

**Viewing Results:**
- Aggregated results are shown to all voters (if `SHOW_RESULTS_TO_VOTERS` is true)
- Each site shows: average rating, vote count, and distribution

**Exporting Full Data:**
1. Visit the poll with `#admin` in the URL: `https://your-poll-url/#admin`
2. An admin panel will appear at the bottom
3. Enter the admin key (from Script Properties)
4. Click "Download Results (CSV)"
5. The CSV contains all votes with timestamps

**Accessing the Raw Data:**
- Open your Google Sheet to see all votes
- Each row is one voter's rating for one site
- You can create pivot tables, charts, etc. in Google Sheets

## Privacy & Data Collection

**What we collect:**
- Voter name or email (as entered, not verified)
- Site ratings (1, 2, 3, or unrated)
- Timestamps (when ratings were created/updated)

**What we don't collect:**
- IP addresses
- Browser fingerprints
- Tracking cookies
- Analytics data

**Who can see what:**
- **All voters:** Aggregated results only (averages, counts, distributions)
- **Poll owner:** Full export of all votes via admin key
- **Never shown:** Individual votes per person (to other voters)

**Data storage:**
- Votes are stored in your Google Sheet (private to you)
- Ratings are cached in the voter's browser (localStorage) for resilience

## Security Considerations

### Passcode Protection

The poll uses a shared passcode to control access. **Important limitations:**

- The passcode is sent in API requests (visible in browser DevTools)
- Anyone with the passcode can vote
- This is a "soft gate" to discourage casual access, not cryptographic security

### Stronger Security Options

For more secure deployments:

1. **Domain-restricted deployment**
   - Set "Who has access" to "Anyone within [your organization]"
   - Voters must be signed into a Google account in your domain
   - Combine with passcode for two-factor access control

2. **Server-side identity verification**
   - Use `Session.getActiveUser().getEmail()` in Apps Script
   - Trust Google's authentication instead of typed names
   - Requires domain-restricted deployment

3. **Private repository**
   - Use a private GitHub repo
   - Share the URL only with intended participants
   - Combine with passcode protection

### What to Keep Private

- **Never commit to public repos:**
  - The web app URL (if using domain restrictions)
  - The passcode
  - The admin key

- **Add to `.gitignore`:**
  ```
  config.js
  ```

- **Commit instead:**
  ```
  config.example.js
  ```

## Customization

### Changing IGBP Colors

Edit the `--igbp-*` CSS variables in `index.html`:

```css
:root {
  --igbp-enf: #1b5e20; /* Evergreen Needleleaf Forest */
  --igbp-ebf: #00897b; /* Evergreen Broadleaf Forest */
  /* ... */
}
```

### Adding Fields to the Export

Modify `handleExport()` in `Code.gs` to include additional computed fields or filters.

### Changing Rating Scale

To use a different scale (e.g., 1-5 stars):
1. Update the buttons in `index.html` (search for "rating-btn")
2. Update validation in `Code.gs` (`handleVote` function)
3. Update aggregation logic to handle new values

### Adding Comments

To allow voters to leave comments per site:
1. Add a `comment` column to the Votes sheet
2. Add a text input to each site card in `index.html`
3. Update the `handleVote` function to accept and validate comments
4. Update the export to include comments

## Troubleshooting

### "API URL not configured" error

- Make sure you've updated `config.js` with your Apps Script web app URL
- The URL should start with `https://script.google.com/macros/`

### Votes not saving

- Check the browser console (F12) for errors
- Verify the passcode is correct
- Make sure the Apps Script is deployed and accessible
- Check that you ran the `setup()` function in Apps Script

### Map not loading

- Check that you have an internet connection (Leaflet loads from CDN)
- Verify that sites have valid `lat` and `lon` values in `sites.json`
- Check browser console for JavaScript errors

### Results not updating

- Results refresh every 30 seconds by default
- Check that `SHOW_RESULTS_TO_VOTERS` is `true` in `config.js`
- Verify multiple voters have actually submitted ratings

### Wrong passcode message

- Passcodes are case-sensitive
- Check for extra spaces in the Script Properties value
- Make sure you're using the POLL_PASSCODE, not the ADMIN_KEY

## Browser Compatibility

Tested and working on:
- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Android)

Requires:
- JavaScript enabled
- localStorage (gracefully degrades if unavailable)
- CSS Grid and Flexbox support

## Maintenance

### Clearing Old Data

To start a new poll or reset data:

1. Open the Google Sheet
2. Delete all rows in the Votes sheet except the header row
3. Or create a new copy of the sheet and update the Apps Script binding

### Archiving Results

To preserve results for later analysis:

1. Export the data via the admin panel (CSV download)
2. Or make a copy of the Google Sheet: File → Make a copy
3. Store in a safe location with appropriate date labels

## License

This project is provided as-is for academic and research use. Feel free to adapt it for your needs.

## Acknowledgments

- **Site data sources:**
  - NEON metadata from AmeriFlux and PhenoCam v3 supplement
  - ICOS metadata from ICOS Carbon Portal
- **Technologies:**
  - [Leaflet](https://leafletjs.com/) for maps
  - [OpenStreetMap](https://www.openstreetmap.org/) for map tiles
  - [Google Apps Script](https://developers.google.com/apps-script) for backend
  - [GitHub Pages](https://pages.github.com/) for hosting

## Questions or Issues?

- Check `DATA_NOTES.md` for known data gaps
- Review `apps-script/README.md` for backend troubleshooting
- Inspect browser console (F12 → Console) for client-side errors
- Check Apps Script execution logs (View → Executions) for server-side errors
