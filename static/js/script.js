const form = document.getElementById("search-form");
const resultsEl = document.getElementById("results");
const statusEl = document.getElementById("status");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const query = document.getElementById("query").value.trim();
  const employmentType = document.getElementById("employment-type").value;
  const datePosted = document.getElementById("date-posted").value;
  const remoteOnly = document.getElementById("remote-only").checked;

  if (!query) return;

  resultsEl.innerHTML = "";
  statusEl.textContent = "Searching across job boards…";

  const params = new URLSearchParams({
    query,
    date_posted: datePosted,
  });
  if (employmentType) params.set("employment_types", employmentType);
  if (remoteOnly) params.set("remote_jobs_only", "true");

  try {
    const res = await fetch(`/api/jobs?${params.toString()}`);
    const data = await res.json();

    if (!res.ok) {
      statusEl.textContent = data.error || "Something went wrong.";
      return;
    }

    if (data.count === 0) {
      statusEl.textContent = "No jobs found. Try a different search.";
      return;
    }

    statusEl.textContent = `Found ${data.count} job${data.count === 1 ? "" : "s"}.`;
    renderJobs(data.results);
  } catch (err) {
    statusEl.textContent = "Network error. Is the server running?";
    console.error(err);
  }
});

function renderJobs(jobs) {
  resultsEl.innerHTML = jobs.map(jobCardHtml).join("");
  // stagger the card-in animation so results wash in like a wave
  const cards = resultsEl.querySelectorAll(".job-card");
  cards.forEach((card, i) => {
    card.style.animationDelay = `${Math.min(i * 60, 480)}ms`;
  });
}

function jobCardHtml(job) {
  const salary =
    job.salary_min && job.salary_max
      ? `${job.salary_currency || ""} ${job.salary_min} - ${job.salary_max}`
      : null;

  return `
    <div class="job-card">
      <h3>${escapeHtml(job.title || "Untitled role")}</h3>
      <div class="company">${escapeHtml(job.company || "Unknown company")}</div>
      <div class="meta">
        ${job.location ? `<span>${escapeHtml(job.location)}</span>` : ""}
        ${job.is_remote ? `<span>Remote</span>` : ""}
        ${job.employment_type ? `<span>${escapeHtml(job.employment_type)}</span>` : ""}
        ${salary ? `<span>${escapeHtml(salary)}</span>` : ""}
      </div>
      <div class="desc">${escapeHtml(job.description || "")}${job.description && job.description.length >= 400 ? "…" : ""}</div>
      ${job.apply_link ? `<a class="apply" href="${job.apply_link}" target="_blank" rel="noopener">Apply Now</a>` : ""}
    </div>
  `;
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}
