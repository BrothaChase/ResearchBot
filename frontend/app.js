const form = document.querySelector("#search-form");
const queryInput = document.querySelector("#query");
const limitInput = document.querySelector("#limit");
const searchButton = document.querySelector("#search-button");
const resultsTitle = document.querySelector("#results-title");
const resultCount = document.querySelector("#result-count");
const status = document.querySelector("#status");
const results = document.querySelector("#results");
const sourceInputs = document.querySelectorAll('input[name="sources"]');
const dateRange = document.getElementById("date-from");

function formatDate(value) {
  if (!value) return "Date unavailable";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Date unavailable";
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(date);
}

function createResultCard(item) {
  const card = document.createElement("article");
  card.className = "result-card";

  const top = document.createElement("div");
  top.className = "card-top";

  const source = document.createElement("span");
  const sourceName = item.source || "Unknown source";
  source.className = `source-badge ${sourceName.toLowerCase().replaceAll(" ", "-")}`;
  source.textContent = sourceName;
  top.append(source);

  if (Number.isFinite(item.points)) {
    const points = document.createElement("span");
    points.className = "points";
    points.textContent = `${item.points} points`;
    top.append(points);
  }
  const heading = document.createElement("h3");
  const link = document.createElement("a");
  link.href = item.url;
  link.target = "_blank";
  link.rel = "noreferrer";
  link.textContent = item.title || "Untitled result";
  heading.append(link);

  const score = document.createElement("span");
  score.className = "ranking-score";

  if (Number.isFinite(item.score)) {
    score.textContent = `Score: ${item.score.toFixed(2)}%`;
  }

  const meta = document.createElement("p");
  meta.className = "result-meta";
  const authors =
    Array.isArray(item.authors) && item.authors.length
      ? item.authors.slice(0, 3).join(", ")
      : "Unknown author";
  meta.textContent = `${authors} · ${formatDate(item.published_at)}`;

  card.append(top, heading, meta, score);
  return card;
}

async function runSearch(query) {
  const selectedSources = getSelectedSources();
  if (selectedSources.length === 0) {
    status.hidden = false;
    status.textContent = "Please select at least one source.";
    return;
  }

  results.replaceChildren();
  resultCount.textContent = "";
  resultsTitle.textContent = `Searching for “${query}”`;
  status.hidden = false;
  status.textContent = "Checking selected sources…";
  searchButton.disabled = true;
  searchButton.textContent = "Searching…";

  try {
    const response = await fetch("/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        sources: selectedSources,
        limit: Number(limitInput.value),
        date_range: dateRange.value,
      }),
    });
    const payload = await response.json().catch(() => ({}));

    if (!response.ok) throw new Error("Search could not be completed.");

    const items = Array.isArray(payload.results) ? payload.results : [];
    resultsTitle.textContent = `Results for “${query}”`;
    resultCount.textContent = `${items.length} result${items.length === 1 ? "" : "s"}`;

    if (!items.length) {
      status.textContent =
        "No results found. Try a broader topic or another phrase.";
      return;
    }

    status.hidden = true;
    results.append(...items.map(createResultCard));
  } catch (error) {
    resultsTitle.textContent = "Search unavailable";
    status.hidden = false;
    status.textContent = `${error.message} Please try again in a moment.`;
  } finally {
    searchButton.disabled = false;
    searchButton.textContent = "Search";
  }
}

function getSelectedSources() {
  // convert all inputs into an array
  const selectedSources = Array.from(sourceInputs);

  const checkedSources = selectedSources.filter((source) => source.checked);

  // get and turn source values into strings and map it to an array.
  const sourceValues = checkedSources.map((source) => source.value);

  return sourceValues;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const query = queryInput.value.trim();
  if (query) runSearch(query);
});

document.querySelectorAll("[data-query]").forEach((button) => {
  button.addEventListener("click", () => {
    queryInput.value = button.dataset.query;
    runSearch(button.dataset.query);
  });
});
