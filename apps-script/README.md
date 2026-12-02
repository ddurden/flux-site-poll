# Google Apps Script Backend - Deployment Guide

This directory contains the Google Apps Script backend for the flux site poll. The backend stores votes in a Google Sheet and provides a REST-like API for the frontend.

## Prerequisites

- A Google account
- Access to Google Sheets and Google Apps Script
- 10-15 minutes for initial setup

## Deployment Steps

### 1. Create a Google Sheet

1. Go to [Google Sheets](https://sheets.google.com)
2. Create a new blank spreadsheet
3. Give it a name like "Flux Site Poll Data"
4. Note the Sheet ID from the URL (the long string between `/d/` and `/edit`)

### 2. Open Apps Script Editor

1. In your Google Sheet, click **Extensions → Apps Script**
2. Delete the default `myFunction()` code
3. Copy and paste the entire contents of `Code.gs` from this directory
4. Save the project (name it "Poll Backend" or similar)

### 3. Set Script Properties (Secrets)

This is where you store the passcode and admin key securely.

1. In the Apps Script editor, click **Project Settings** (gear icon on the left sidebar)
2. Scroll down to **Script Properties**
3. Click **Add script property** and add:
   - **Property:** `POLL_PASSCODE`
   - **Value:** Choose a strong passcode (e.g., a random phrase or generated string)
   - Click **Save script property**
4. Click **Add script property** again and add:
   - **Property:** `ADMIN_KEY`
   - **Value:** Choose a different strong key for admin access (for exporting data)
   - Click **Save script property**

**Important:** Do not share these values publicly. Give the passcode only to poll participants. Keep the admin key private.

### 4. Run Setup Function

This creates the necessary sheets and headers.

1. In the Apps Script editor, select the `setup` function from the dropdown at the top
2. Click **Run** (play button icon)
3. You'll be asked to authorize the script:
   - Click **Review permissions**
   - Choose your Google account
   - Click **Advanced** → **Go to [Project name] (unsafe)**
     - Note: This warning appears because it's your own unpublished script. It's safe to proceed.
   - Click **Allow**
4. Check the **Execution log** (bottom panel) - you should see "Setup complete!"
5. Go back to your Google Sheet and verify that two new sheets were created: `Votes` and `Config`

### 5. Deploy as Web App

1. In the Apps Script editor, click **Deploy → New deployment**
2. Click the gear icon **⚙** next to "Select type" and choose **Web app**
3. Configure the deployment:
   - **Description:** "Initial deployment" (or leave blank)
   - **Execute as:** **Me** (your Google account)
   - **Who has access:** Choose one:
     - **Anyone:** Anyone with the link can vote (passcode is the only protection)
     - **Anyone within [your organization]:** Only people in your Google Workspace domain (recommended for internal polls)
4. Click **Deploy**
5. **Copy the Web app URL** - it will look like:
   ```
   https://script.google.com/macros/s/AKfycby.../exec
   ```
6. **Important:** Save this URL securely - you'll need it for the frontend configuration

### 6. Configure the Frontend

1. Open `config.js` in the root of this repository
2. Replace `YOUR_APPS_SCRIPT_WEB_APP_URL_HERE` with the Web app URL you just copied
3. Save the file

### 7. Test the Backend

You can test the backend directly in your browser:

1. Visit this URL (replace `YOUR_URL` with your Web app URL and `YOUR_PASSCODE` with your actual passcode):
   ```
   YOUR_URL?action=results&passcode=YOUR_PASSCODE
   ```
2. You should see a JSON response like:
   ```json
   {"ok":true,"sites":{},"participants":0}
   ```
3. If you see `{"ok":false,"error":"bad_passcode"}`, check your passcode

## Updating the Backend

If you need to modify the Apps Script code:

1. Make changes in the Apps Script editor
2. Save the changes (Ctrl/Cmd + S)
3. Click **Deploy → Manage deployments**
4. Click the edit icon (pencil) next to your existing deployment
5. Click **Version: New version** (this is important!)
6. Click **Deploy**

**Note:** The Web app URL stays the same, so you don't need to update `config.js`

## Deployment Options

### Option A: Public Poll (Anyone)

- **Who has access:** Anyone
- **Security:** Passcode only (visible in network requests)
- **Best for:** Informal polls where the risk of unwanted votes is low

### Option B: Domain-Restricted Poll

- **Who has access:** Anyone within [your organization]
- **Security:** Must be signed into a Google account in your domain + passcode
- **Best for:** Internal organizational polls
- **Note:** Voters will need to be signed into Google when they visit the poll

### Option C: Enhanced Security (Domain + Server-Side Identity)

For higher security, you can modify the backend to use Google's authenticated user:

1. Change "Who has access" to "Anyone within [your organization]"
2. In `Code.gs`, replace the voter identity line in `handleVote()`:
   ```javascript
   const voter = Session.getActiveUser().getEmail();
   ```
   This uses the voter's actual Google email instead of trusting their typed name.
3. Update the frontend to not ask for an email (optional enhancement)

## Sheet Structure

### Votes Sheet

| Column | Description |
|--------|-------------|
| updated_at | ISO timestamp of when the vote was last updated |
| voter_id | Lowercased voter name/email (unique identifier) |
| display_name | Original name as entered by voter |
| site_id | Site identifier (e.g., US-xAB, BE-Bra) |
| rating | 1 (Low), 2 (Medium), or 3 (High) |

Each row represents one voter's rating for one site. Ratings can be updated or deleted.

### Config Sheet

Optional sheet for non-secret configuration values.

## Data Privacy

- **What is collected:** Voter name/email (as entered), site ratings, and timestamps
- **What is stored:** All votes in the Google Sheet (only you and collaborators can access the sheet)
- **What is shared:** Only aggregated results (averages, counts, distributions) are shown to participants
- **Admin access:** The owner can export full vote data using the admin key
- **No tracking:** No IP addresses, analytics, or third-party trackers

## Troubleshooting

### "Script function not found: doGet"

Make sure you deployed as a **Web app**, not as an API executable.

### "bad_passcode" error

Check that:
1. The passcode in Script Properties matches what you're using
2. There are no extra spaces in the Script Properties value
3. The passcode is case-sensitive

### "locked" error

The script couldn't acquire a write lock within 10 seconds. This usually happens under very high concurrent load. The frontend will retry automatically.

### Rate limiting

Each voter is limited to 60 vote API calls per minute. This prevents abuse while allowing normal editing.

### Need to change the passcode or admin key?

1. Go to **Project Settings → Script Properties**
2. Click the edit icon next to the property
3. Change the value
4. Share the new passcode with participants (if applicable)

## Security Notes

- The passcode is visible to anyone who inspects the network requests in the browser
- For stronger security, use domain-restricted deployment
- Do not commit your `config.js` with the real Web app URL if using restricted access
- The admin key should never be shared - it allows full data export
- Consider the passcode as a "soft gate" to discourage casual voting, not cryptographic security

## Cost

Google Apps Script and Google Sheets are free for normal use. Quotas:

- Script runtime: 6 minutes per execution (more than sufficient for this poll)
- Triggers: 90 minutes of runtime per day (not used in this app)
- URL Fetch calls: 20,000 per day (not used in this app)
- Email: 100 per day (not used in this app)

This poll should work fine even with hundreds of participants voting on 100+ sites.
