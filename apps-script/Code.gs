/**
 * NEON + ICOS Flux Site Priority Poll - Backend
 * Google Apps Script web app for collecting and aggregating votes
 *
 * Deploy: Deploy → New deployment → Web app
 * Execute as: Me
 * Access: Anyone (or Anyone within your domain)
 */

// Site IDs allowed (all NEON and ICOS sites from the poll)
const SITE_IDS = new Set([
  // NEON sites
  'US-xAB', 'US-xAE', 'US-xBA', 'US-xBL', 'US-xBN', 'US-xBR', 'US-xCL', 'US-xCP',
  'US-xDC', 'US-xDJ', 'US-xDL', 'US-xDS', 'US-xGR', 'US-xHA', 'US-xHE', 'US-xJE',
  'US-xJR', 'US-xKA', 'US-xKZ', 'US-xLE', 'US-xMB', 'US-xML', 'US-xNG', 'US-xNQ',
  'US-xNW', 'US-xPU', 'US-xRM', 'US-xRN', 'US-xSB', 'US-xSC', 'US-xSE', 'US-xSJ',
  'US-xSL', 'US-xSP', 'US-xSR', 'US-xST', 'US-xTA', 'US-xTE', 'US-xTL', 'US-xTR',
  'US-xUK', 'US-xUN', 'US-xWD', 'US-xWR', 'US-xYE',
  // ICOS sites (partial list, expand as needed)
  'BE-Bra', 'BE-Lon', 'BE-Maa', 'CH-Cha', 'CH-Dav', 'CH-Oe2',
  'DE-Gri', 'DE-HoH', 'DE-Kli', 'DE-Tha',
  'FI-Hyy',
  'FR-Bil', 'FR-Fon', 'FR-Gri', 'FR-Hes', 'FR-Pue',
  'IT-Col',
  'SE-Deg', 'SE-Sto', 'SE-Svb',
]);

const MAX_BODY_SIZE = 50000; // bytes
const RATE_LIMIT_PER_MINUTE = 60;

/**
 * One-time setup: creates sheets and headers
 * Run this manually after deploying the script
 */
function setup() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // Create Votes sheet
  let votesSheet = ss.getSheetByName('Votes');
  if (!votesSheet) {
    votesSheet = ss.insertSheet('Votes');
    votesSheet.appendRow(['updated_at', 'voter_id', 'display_name', 'site_id', 'rating']);
    votesSheet.getRange(1, 1, 1, 5).setFontWeight('bold');
  }

  // Create Config sheet (optional)
  let configSheet = ss.getSheetByName('Config');
  if (!configSheet) {
    configSheet = ss.insertSheet('Config');
    configSheet.appendRow(['key', 'value']);
    configSheet.appendRow(['created', new Date().toISOString()]);
    configSheet.getRange(1, 1, 1, 2).setFontWeight('bold');
  }

  Logger.log('Setup complete! Sheet ID: ' + ss.getId());
  Logger.log('Remember to set Script Properties: POLL_PASSCODE and ADMIN_KEY');
}

/**
 * Main entry point for HTTP requests
 */
function doGet(e) {
  try {
    const action = e.parameter.action;

    if (action === 'results') {
      return handleResults(e.parameter);
    } else if (action === 'mine') {
      return handleMine(e.parameter);
    } else if (action === 'export') {
      return handleExport(e.parameter);
    } else {
      return jsonResponse({ ok: false, error: 'unknown_action' });
    }
  } catch (error) {
    Logger.log('doGet error: ' + error.toString());
    return jsonResponse({ ok: false, error: 'server_error' });
  }
}

/**
 * Main entry point for POST requests
 */
function doPost(e) {
  try {
    // Parse JSON from text/plain body
    const body = e.postData.contents;
    if (body.length > MAX_BODY_SIZE) {
      return jsonResponse({ ok: false, error: 'body_too_large' });
    }

    const data = JSON.parse(body);

    if (data.action === 'vote') {
      return handleVote(data);
    } else {
      return jsonResponse({ ok: false, error: 'unknown_action' });
    }
  } catch (error) {
    Logger.log('doPost error: ' + error.toString());
    return jsonResponse({ ok: false, error: 'bad_input' });
  }
}

/**
 * GET /results - Return aggregated results for all sites
 */
function handleResults(params) {
  const passcode = params.passcode;
  if (!checkPasscode(passcode)) {
    return jsonResponse({ ok: false, error: 'bad_passcode' });
  }

  const votesSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Votes');
  if (!votesSheet) {
    return jsonResponse({ ok: true, sites: {}, participants: 0 });
  }

  const data = votesSheet.getDataRange().getValues();
  if (data.length <= 1) {
    return jsonResponse({ ok: true, sites: {}, participants: 0 });
  }

  // Aggregate by site
  const siteStats = {};
  const voters = new Set();

  for (let i = 1; i < data.length; i++) {
    const [updated_at, voter_id, display_name, site_id, rating] = data[i];
    if (!site_id || !rating) continue;

    voters.add(voter_id);

    if (!siteStats[site_id]) {
      siteStats[site_id] = { n: 0, sum: 0, c1: 0, c2: 0, c3: 0 };
    }

    const r = parseInt(rating);
    if (r >= 1 && r <= 3) {
      siteStats[site_id].n++;
      siteStats[site_id].sum += r;
      if (r === 1) siteStats[site_id].c1++;
      if (r === 2) siteStats[site_id].c2++;
      if (r === 3) siteStats[site_id].c3++;
    }
  }

  // Calculate averages
  const sites = {};
  for (const site_id in siteStats) {
    const stats = siteStats[site_id];
    sites[site_id] = {
      n: stats.n,
      avg: stats.n > 0 ? stats.sum / stats.n : 0,
      c1: stats.c1,
      c2: stats.c2,
      c3: stats.c3,
    };
  }

  return jsonResponse({
    ok: true,
    sites: sites,
    participants: voters.size,
  });
}

/**
 * GET /mine - Return one voter's ratings
 */
function handleMine(params) {
  const passcode = params.passcode;
  const voter = params.voter;

  if (!checkPasscode(passcode)) {
    return jsonResponse({ ok: false, error: 'bad_passcode' });
  }

  if (!voter || voter.length < 3 || voter.length > 120) {
    return jsonResponse({ ok: false, error: 'bad_input' });
  }

  const votesSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Votes');
  if (!votesSheet) {
    return jsonResponse({ ok: true, ratings: {} });
  }

  const data = votesSheet.getDataRange().getValues();
  const ratings = {};

  for (let i = 1; i < data.length; i++) {
    const [updated_at, voter_id, display_name, site_id, rating] = data[i];
    if (voter_id === voter && site_id && rating) {
      ratings[site_id] = parseInt(rating);
    }
  }

  return jsonResponse({ ok: true, ratings: ratings });
}

/**
 * POST /vote - Save or update voter's ratings
 */
function handleVote(data) {
  const passcode = data.passcode;
  const voter = data.voter;
  const name = data.name;
  const ratings = data.ratings;

  // Validate passcode
  if (!checkPasscode(passcode)) {
    return jsonResponse({ ok: false, error: 'bad_passcode' });
  }

  // Validate voter
  if (!voter || voter.length < 3 || voter.length > 120) {
    return jsonResponse({ ok: false, error: 'bad_input', message: 'voter must be 3-120 chars' });
  }

  if (!name || name.length < 1 || name.length > 120) {
    return jsonResponse({ ok: false, error: 'bad_input', message: 'name must be 1-120 chars' });
  }

  // Validate ratings
  if (!ratings || typeof ratings !== 'object') {
    return jsonResponse({ ok: false, error: 'bad_input', message: 'ratings must be an object' });
  }

  // Rate limiting
  if (!checkRateLimit(voter)) {
    return jsonResponse({ ok: false, error: 'rate_limited' });
  }

  // Validate each rating
  for (const site_id in ratings) {
    if (!SITE_IDS.has(site_id)) {
      return jsonResponse({ ok: false, error: 'bad_input', message: 'invalid site_id: ' + site_id });
    }

    const rating = ratings[site_id];
    if (rating !== null && rating !== 1 && rating !== 2 && rating !== 3) {
      return jsonResponse({ ok: false, error: 'bad_input', message: 'rating must be 1, 2, 3, or null' });
    }
  }

  // Acquire lock
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
  } catch (e) {
    return jsonResponse({ ok: false, error: 'locked' });
  }

  try {
    const votesSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Votes');
    if (!votesSheet) {
      throw new Error('Votes sheet not found. Run setup() first.');
    }

    // Load existing votes into a map for efficient updates
    const data = votesSheet.getDataRange().getValues();
    const voteMap = {}; // key: voter_id|site_id, value: row index

    for (let i = 1; i < data.length; i++) {
      const [updated_at, voter_id, display_name, site_id, rating] = data[i];
      const key = voter_id + '|' + site_id;
      voteMap[key] = i + 1; // 1-indexed row number
    }

    const timestamp = new Date().toISOString();
    const updates = [];
    const deletes = [];

    // Process each rating
    for (const site_id in ratings) {
      const rating = ratings[site_id];
      const key = voter + '|' + site_id;

      if (rating === null) {
        // Delete this rating
        const rowNum = voteMap[key];
        if (rowNum) {
          deletes.push(rowNum);
        }
      } else {
        // Upsert this rating
        const rowNum = voteMap[key];
        if (rowNum) {
          // Update existing row
          updates.push({ row: rowNum, data: [timestamp, voter, name, site_id, rating] });
        } else {
          // Append new row
          votesSheet.appendRow([timestamp, voter, name, site_id, rating]);
        }
      }
    }

    // Apply updates
    updates.forEach(update => {
      votesSheet.getRange(update.row, 1, 1, 5).setValues([update.data]);
    });

    // Apply deletes (in reverse order to avoid shifting indices)
    deletes.sort((a, b) => b - a);
    deletes.forEach(rowNum => {
      votesSheet.deleteRow(rowNum);
    });

    return jsonResponse({ ok: true });

  } catch (error) {
    Logger.log('handleVote error: ' + error.toString());
    return jsonResponse({ ok: false, error: 'server_error' });
  } finally {
    lock.releaseLock();
  }
}

/**
 * GET /export - Export full vote data (admin only)
 */
function handleExport(params) {
  const adminKey = params.admin;

  if (!checkAdminKey(adminKey)) {
    return jsonResponse({ ok: false, error: 'bad_admin_key' });
  }

  const votesSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Votes');
  if (!votesSheet) {
    return jsonResponse({ ok: true, votes: [] });
  }

  const data = votesSheet.getDataRange().getValues();
  if (data.length <= 1) {
    return jsonResponse({ ok: true, votes: [] });
  }

  const headers = data[0];
  const votes = [];

  for (let i = 1; i < data.length; i++) {
    const row = {};
    for (let j = 0; j < headers.length; j++) {
      row[headers[j]] = data[i][j];
    }
    votes.push(row);
  }

  return jsonResponse({ ok: true, votes: votes });
}

/**
 * Check passcode against Script Properties
 */
function checkPasscode(passcode) {
  const correct = PropertiesService.getScriptProperties().getProperty('POLL_PASSCODE');
  return passcode && correct && passcode === correct;
}

/**
 * Check admin key against Script Properties
 */
function checkAdminKey(key) {
  const correct = PropertiesService.getScriptProperties().getProperty('ADMIN_KEY');
  return key && correct && key === correct;
}

/**
 * Simple rate limiting using CacheService
 * Returns true if request is allowed, false if rate limited
 */
function checkRateLimit(voter) {
  const cache = CacheService.getScriptCache();
  const key = 'ratelimit_' + voter;
  const count = cache.get(key);

  if (count === null) {
    cache.put(key, '1', 60); // Start counter, expires in 60 seconds
    return true;
  }

  const num = parseInt(count);
  if (num >= RATE_LIMIT_PER_MINUTE) {
    return false;
  }

  cache.put(key, String(num + 1), 60);
  return true;
}

/**
 * Create a JSON response
 */
function jsonResponse(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
