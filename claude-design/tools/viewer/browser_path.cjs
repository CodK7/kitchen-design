// Headless browser for the screenshot / timing scripts: BROWSER env, else Edge, else Chrome (whichever is installed).
const fs = require('fs');
const CANDIDATES = [
  process.env.BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
].filter(Boolean);
module.exports = CANDIDATES.find((p) => fs.existsSync(p)) || CANDIDATES[0];
