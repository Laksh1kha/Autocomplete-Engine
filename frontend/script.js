const input = document.getElementById("searchInput");
const resultsPanel = document.getElementById("resultsPanel");
const hint = document.getElementById("hint");
let debounceTimer = null;
let latestRequest = 0;

const number = value => Number(value || 0).toLocaleString();

function showEmpty(title, message) {
  resultsPanel.innerHTML = `<div class="empty-state"><span class="empty-icon">⌕</span><strong>${escapeHtml(title)}</strong><span>${escapeHtml(message)}</span></div>`;
  document.getElementById("resultCount").textContent = "0 suggestions";
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  }[char]));
}

function renderSuggestions(suggestions, prefix) {
  if (!suggestions.length) {
    showEmpty("No matching words", `No words begin with “${prefix}”. Try another prefix.`);
    return;
  }
  resultsPanel.innerHTML = suggestions.map(item => {
    const word = escapeHtml(item.word);
    const safePrefix = escapeHtml(prefix);
    const rest = word.slice(safePrefix.length);
    const score = Math.max(0, Math.min(100, Number(item.popularity)));
    return `<div class="suggestion">
      <span class="word"><span class="word-prefix">${safePrefix}</span>${rest}</span>
      <span class="score-wrap"><span class="score-track"><span class="score-fill" style="display:block;width:${score}%"></span></span>${score}</span>
    </div>`;
  }).join("");
  document.getElementById("resultCount").textContent = `${number(suggestions.length)} suggestions · popularity ↓`;
}

function renderMetrics(metrics) {
  document.getElementById("datasetSize").textContent = number(metrics.dataset_words);
  document.getElementById("linearChecks").textContent = number(metrics.linear_words_checked);
  document.getElementById("trieVisits").textContent = number(metrics.trie_nodes_visited);
  document.getElementById("avoided").textContent = number(metrics.nonmatching_word_entries_not_individually_checked);
  document.getElementById("metricNote").textContent = metrics.note;
}

async function performSearch() {
  const prefix = input.value.trim().toLowerCase();
  if (!prefix) {
    hint.textContent = "Start typing at least one letter (A–Z).";
    showEmpty("Your suggestions will appear here", "Enter a prefix to begin searching.");
    document.getElementById("metricNote").textContent = "Search to see the comparison. Counts describe algorithm operations, not elapsed time.";
    return;
  }
  if (!/^[a-z]{1,50}$/.test(prefix)) {
    hint.textContent = "Please use English letters A–Z only (maximum 50 characters).";
    showEmpty("Input needs attention", "Remove spaces, numbers or special characters.");
    return;
  }

  const requestId = ++latestRequest;
  hint.textContent = "Searching the Trie…";
  try {
    const response = await fetch(`/api/search?prefix=${encodeURIComponent(prefix)}`);
    const payload = await response.json();
    if (requestId !== latestRequest) return;
    if (!response.ok) throw new Error(payload.error || "Search failed.");
    renderSuggestions(payload.suggestions, prefix);
    renderMetrics(payload.metrics);
    hint.textContent = `${payload.total_matches} matching word${payload.total_matches === 1 ? "" : "s"} found for “${prefix}”.`;
  } catch (error) {
    if (requestId !== latestRequest) return;
    hint.textContent = error.message;
    showEmpty("Could not complete search", "Check that the Flask server is running, then try again.");
  }
}

input.addEventListener("input", () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(performSearch, 120);
});

async function loadDatasetStats() {
  try {
    const response = await fetch("/api/stats");
    if (!response.ok) throw new Error("Could not load dataset details.");
    const info = await response.json();
    document.getElementById("datasetNote").textContent = `${number(info.word_count)} words · synthetic demo scores`;
  } catch {
    document.getElementById("datasetNote").textContent = "Dataset information unavailable";
  }
}
loadDatasetStats();
