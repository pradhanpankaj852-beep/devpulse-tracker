const API_BASE = "http://127.0.0.1:8000";

const tabBtns = document.querySelectorAll(".tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");
const refreshBtn = document.getElementById("refresh-btn");

const analyzeForm = document.getElementById("analyze-form");
const analyzeStatus = document.getElementById("analyze-status");

const resolveForm = document.getElementById("resolve-form");
const resolveStatus = document.getElementById("resolve-status");

const summaryContainer = document.getElementById("summary-container");

function showStatus(el, message, isError = false) {
  el.textContent = message;
  el.classList.toggle("error", isError);
  if (message) {
    setTimeout(() => {
      if (el.textContent === message) el.textContent = "";
    }, 5000);
  }
}

// Tab switching
tabBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = btn.dataset.tab;
    tabBtns.forEach((b) => {
      const isActive = b === btn;
      b.classList.toggle("active", isActive);
      b.setAttribute("aria-selected", String(isActive));
    });
    tabPanels.forEach((p) => {
      p.classList.toggle("active", p.dataset.panel === target);
    });
  });
});

// Dynamically renders the analytics summary whether it's an array of rows or an object
function renderSummary(data) {
  const rows = Array.isArray(data)
    ? data
    : Array.isArray(data?.summary)
    ? data.summary
    : Array.isArray(data?.data)
    ? data.data
    : null;

  if (rows && rows.length > 0) {
    const keys = Object.keys(rows[0]);
    summaryContainer.innerHTML = `
      <div class="table-wrap">
        <table>
          <thead>
            <tr>${keys.map((k) => `<th>${k.replace(/_/g, " ")}</th>`).join("")}</tr>
          </thead>
          <tbody>
            ${rows
              .map(
                (row) => `<tr>${keys.map((k) => `<td>${row[k] ?? "-"}</td>`).join("")}</tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    `;
    return;
  }

  if (rows && rows.length === 0) {
    summaryContainer.innerHTML = `<p class="empty-state">No error logs recorded yet.</p>`;
    return;
  }

  summaryContainer.innerHTML = `<pre class="json-box">${JSON.stringify(data, null, 2)}</pre>`;
}

// GET /analytics/summary
async function loadSummary() {
  summaryContainer.innerHTML = `<p class="empty-state">Loading analytics summary...</p>`;
  try {
    const res = await fetch(`${API_BASE}/analytics/summary`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    renderSummary(data);
  } catch (err) {
    summaryContainer.innerHTML = `<p class="empty-state">Unable to load summary. Is your DevPulse FastAPI server running?</p>`;
    console.error("Summary fetch error:", err);
  }
}

refreshBtn.addEventListener("click", loadSummary);

// POST /logs/analyze
analyzeForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const project_id = Number(document.getElementById("project-id").value);
  const raw_traceback = document.getElementById("raw-traceback").value.trim();

  try {
    const res = await fetch(`${API_BASE}/logs/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ project_id, raw_traceback }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to log error.");

    showStatus(analyzeStatus, data.message || "Error logged and classified!");
    analyzeForm.reset();
    document.getElementById("project-id").value = project_id;
    loadSummary();
  } catch (err) {
    showStatus(analyzeStatus, err.message || "Error submitting log.", true);
  }
});

// PATCH /logs/{log_id}/resolve
resolveForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const log_id = Number(document.getElementById("log-id").value);
  const fixed_by = document.getElementById("fixed-by").value.trim();
  const fix_summary = document.getElementById("fix-summary").value.trim();

  try {
    const res = await fetch(`${API_BASE}/logs/${log_id}/resolve`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ fix_summary, fixed_by }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to resolve issue.");

    showStatus(resolveStatus, data.message || "Error marked as resolved!");
    resolveForm.reset();
    loadSummary();
  } catch (err) {
    showStatus(resolveStatus, err.message || "Error resolving log.", true);
  }
});

// Initial load
loadSummary();