# Quick Deployment Guide

This is a condensed, step-by-step guide to get your poll live in ~30 minutes.

## Overview

You'll deploy two components:
1. **Backend** - Google Apps Script (stores votes in a Google Sheet)
2. **Frontend** - GitHub Pages (static website)

## Part 1: Backend (15 minutes)

### Step 1: Create Google Sheet
1. Go to [sheets.google.com](https://sheets.google.com)
2. Create new spreadsheet → name it "Flux Site Poll"

### Step 2: Add Apps Script
1. In the sheet: **Extensions** → **Apps Script**
2. Delete the default code
3. Copy all content from `apps-script/Code.gs`
4. Paste it in
5. **Save** (Ctrl/Cmd + S)

### Step 3: Set Secrets
1. Click **Project Settings** ⚙️ (left sidebar)
2. Scroll to **Script Properties**
3. Click **Add script property**:
   - Property: `POLL_PASSCODE`
   - Value: `yourSecretPasscode123` (choose your own!)
4. Add another property:
   - Property: `ADMIN_KEY`
   - Value: `yourAdminKey456` (choose a different one!)

### Step 4: Run Setup
1. At the top, select function: `setup`
2. Click **Run** ▶️
3. Authorize when prompted (click through the warnings - it's your own script)
4. Check that `Votes` and `Config` sheets appeared in your Google Sheet

### Step 5: Deploy
1. **Deploy** → **New deployment**
2. Type: Select **Web app** ⚙️
3. Settings:
   - Execute as: **Me**
   - Who has access: **Anyone** (or "Anyone within..." for internal polls)
4. **Deploy**
5. **COPY THE URL** - looks like:
   ```
   https://script.google.com/macros/s/AKfycby...xYz/exec
   ```

### Step 6: Test Backend
Open this URL in your browser (replace with your values):
```
YOUR_SCRIPT_URL?action=results&passcode=yourSecretPasscode123
```

You should see: `{"ok":true,"sites":{},"participants":0}`

✅ Backend complete!

---

## Part 2: Frontend (10 minutes)

### Step 7: Update Config
Edit `config.js`:
```javascript
window.POLL_CONFIG = {
  API_URL: "https://script.google.com/macros/s/AKfycby...xYz/exec", // YOUR URL HERE
  POLL_TITLE: "NEON + ICOS Flux Site Priority Poll",
  SHOW_RESULTS_TO_VOTERS: true,
  RESULTS_REFRESH_INTERVAL: 30000,
};
```

### Step 8: Initialize Git (if not already a repo)
```bash
git init
git add .
git commit -m "Initial commit: Flux site poll"
```

### Step 9: Create GitHub Repo

**Option A: Using GitHub website**
1. Go to [github.com/new](https://github.com/new)
2. Name: `flux-site-poll` (or any name)
3. Make it **Public**
4. Don't initialize (you already have files)
5. Click **Create repository**

**Option B: Using GitHub CLI**
```bash
gh repo create flux-site-poll --public --source=. --remote=origin --push
```

### Step 10: Push Code
```bash
git remote add origin https://github.com/YOUR_USERNAME/flux-site-poll.git
git branch -M main
git push -u origin main
```

### Step 11: Enable GitHub Pages
1. Go to your repo on GitHub
2. **Settings** → **Pages**
3. Source: **Deploy from a branch**
4. Branch: **main** / **/ (root)**
5. **Save**

Wait 2-3 minutes, then visit:
```
https://YOUR_USERNAME.github.io/flux-site-poll/
```

✅ Frontend complete!

---

## Part 3: Share with Colleagues

### Send Two Messages

**Message 1 - The Link:**
> Hi team,
>
> Please rate flux sites for our analysis priority at:
> https://YOUR_USERNAME.github.io/flux-site-poll/
>
> You'll need the passcode which I'll send separately.

**Message 2 - The Passcode** (different channel or email):
> Passcode: yourSecretPasscode123

**Why separate?** Prevents the passcode from being easily searchable alongside the URL.

---

## Testing the Full Flow

1. Open the poll URL
2. Enter any name/email
3. Enter the passcode
4. Rate a few sites (click Low/Medium/High buttons)
5. Refresh the page - your ratings should persist
6. Open in incognito/private window as a different user
7. Rate some sites
8. Check that the results update (averages, counts, bars)

---

## Exporting Results (Admin)

1. Visit: `https://YOUR_USERNAME.github.io/flux-site-poll/#admin`
2. Scroll to bottom - admin panel appears
3. Enter your admin key (the one from Script Properties)
4. Click **Download Results (CSV)**

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "API URL not configured" | Update `config.js` with your Apps Script URL |
| "bad_passcode" | Check Script Properties, it's case-sensitive |
| Votes not saving | Check browser console (F12) for errors |
| Map not showing | Check internet connection (loads tiles from web) |
| GitHub Pages 404 | Wait 2-3 minutes after enabling Pages |

---

## Security Settings

### Public Poll (Anyone)
- ✅ Easy to share
- ⚠️ Passcode visible in network requests
- Use for: Informal polls, low-stakes voting

### Domain-Restricted (Internal Only)
Change Apps Script deployment:
1. **Deploy** → **Manage deployments** → **Edit**
2. Who has access: **Anyone within [your organization]**
3. **Deploy**

Voters must be signed into Google (your domain).

---

## Updating After Deployment

### To change the backend code:
1. Edit in Apps Script editor
2. **Save**
3. **Deploy** → **Manage deployments** → **Edit**
4. Version: **New version**
5. **Deploy**

(The URL stays the same, no frontend changes needed)

### To update the frontend:
```bash
git add .
git commit -m "Update: description of changes"
git push origin main
```

GitHub Pages updates automatically in 1-2 minutes.

---

## Data Privacy Checklist

- [ ] Passcode is not committed to public repo
- [ ] Admin key is kept private
- [ ] If using domain restriction, `config.js` is in `.gitignore`
- [ ] Voters know what data is collected (name, ratings, timestamps)
- [ ] You know who can export full data (you, via admin key)

---

## Cost

**$0.00** - Everything is free:
- Google Apps Script: Free
- Google Sheets: Free (15 GB quota)
- GitHub Pages: Free for public repos
- Leaflet & OpenStreetMap: Free

---

## Next Steps

1. **Test thoroughly** with a few colleagues before wide release
2. **Complete ICOS data** - see `DATA_NOTES.md` for missing stations
3. **Customize colors** - edit CSS variables in `index.html`
4. **Set up analytics** (optional) - add Google Analytics or similar
5. **Archive results** - export CSV periodically for backup

---

## Getting Help

- **Backend issues:** See `apps-script/README.md`
- **Frontend issues:** See main `README.md`
- **Data issues:** See `DATA_NOTES.md`
- **Check logs:**
  - Frontend: Browser console (F12)
  - Backend: Apps Script → Executions

Good luck with your poll! 🎉
