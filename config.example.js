// Poll configuration
// Copy this file to config.js and update the values

window.POLL_CONFIG = {
  // Google Apps Script web app URL (get this after deploying Code.gs)
  // Example: "https://script.google.com/macros/s/AKfycby.../exec"
  API_URL: "YOUR_APPS_SCRIPT_WEB_APP_URL_HERE",

  // Poll title shown at the top of the page
  POLL_TITLE: "NEON + ICOS Flux Site Priority Poll",

  // Show aggregated results to all voters (averages, counts, distribution)
  SHOW_RESULTS_TO_VOTERS: true,

  // Include ICOS Associated stations (in addition to Class 1 and Class 2)
  INCLUDE_ICOS_ASSOCIATED: false,

  // Auto-refresh results interval (milliseconds)
  RESULTS_REFRESH_INTERVAL: 30000, // 30 seconds
};
