(() => {
  const form = document.getElementById("filter-form");
  const citySelect = document.getElementById("city-filter");
  const titleInput = document.getElementById("title-search");
  const resetButton = document.getElementById("reset-filters");
  const resultCount = document.getElementById("result-count");
  const liveStatus = document.getElementById("live-status");
  const errorBox = document.getElementById("error-message");
  const emptyBox = document.getElementById("empty-state");
  const jobList = document.getElementById("job-list");

  let allJobs = [];
  let announceTimer = null;

  function safeHttpUrl(rawUrl) {
    if (!rawUrl) return null;
    try {
      const parsed = new URL(rawUrl, window.location.href);
      return parsed.protocol === "http:" || parsed.protocol === "https:" ? parsed.href : null;
    } catch {
      return null;
    }
  }

  function announceStatus(message) {
    clearTimeout(announceTimer);
    announceTimer = setTimeout(() => {
      liveStatus.textContent = message;
    }, 250);
  }

  function populateCities(jobs) {
    const cities = Array.from(new Set(jobs.map((job) => job.city).filter(Boolean))).sort((a, b) =>
      a.localeCompare(b)
    );
    for (const city of cities) {
      const option = document.createElement("option");
      option.value = city;
      option.textContent = city;
      citySelect.appendChild(option);
    }
  }

  function createMetaTag(text) {
    const span = document.createElement("span");
    span.className = "job-tag";
    span.textContent = text;
    return span;
  }

  function createJobCard(job) {
    const item = document.createElement("li");
    const card = document.createElement("article");
    card.className = "job-card";

    const heading = document.createElement("h2");
    heading.className = "job-title";

    const validUrl = safeHttpUrl(job.url);
    if (validUrl) {
      const link = document.createElement("a");
      link.href = validUrl;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = job.title || "Untitled role";
      heading.appendChild(link);
    } else {
      heading.textContent = job.title || "Untitled role";
    }

    const company = document.createElement("p");
    company.className = "job-company";
    company.textContent = job.company || "Unknown company";

    const meta = document.createElement("div");
    meta.className = "job-meta";
    if (job.city) meta.appendChild(createMetaTag(job.city));
    if (job.experience) meta.appendChild(createMetaTag(job.experience));
    if (job.posted_on) meta.appendChild(createMetaTag(`Posted ${job.posted_on}`));

    card.append(heading, company, meta);
    item.appendChild(card);
    return item;
  }

  function render() {
    const selectedCity = citySelect.value;
    const query = titleInput.value.trim().toLowerCase();

    const filtered = allJobs.filter((job) => {
      const matchesCity = !selectedCity || job.city === selectedCity;
      const matchesTitle = !query || (job.title || "").toLowerCase().includes(query);
      return matchesCity && matchesTitle;
    });

    const countText =
      filtered.length === allJobs.length
        ? `Showing ${filtered.length} fresher ${filtered.length === 1 ? "job" : "jobs"}`
        : `Showing ${filtered.length} of ${allJobs.length} fresher jobs`;
    resultCount.textContent = countText;
    announceStatus(countText);

    jobList.replaceChildren();
    errorBox.hidden = true;

    if (filtered.length === 0) {
      emptyBox.textContent =
        allJobs.length === 0
          ? "No fresher jobs are available right now."
          : "No fresher jobs match your current filters. Try clearing the city or title search.";
      emptyBox.hidden = false;
      return;
    }

    emptyBox.hidden = true;
    const fragment = document.createDocumentFragment();
    for (const job of filtered) {
      fragment.appendChild(createJobCard(job));
    }
    jobList.appendChild(fragment);
  }

  function showError(message) {
    resultCount.textContent = "Unable to load jobs";
    emptyBox.hidden = true;
    jobList.replaceChildren();
    errorBox.textContent = message;
    errorBox.hidden = false;
  }

  async function init() {
    try {
      const response = await fetch("./jobs.json");
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      if (!Array.isArray(data)) {
        throw new Error("Invalid feed format");
      }
      allJobs = data;
      populateCities(allJobs);
      render();
    } catch {
      showError(
        "Could not load the job feed (jobs.json). Make sure you generated docs/jobs.json and are serving the site over HTTP."
      );
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    render();
  });

  citySelect.addEventListener("change", render);
  titleInput.addEventListener("input", render);

  resetButton.addEventListener("click", () => {
    citySelect.value = "";
    titleInput.value = "";
    render();
    titleInput.focus();
  });

  init();
})();

