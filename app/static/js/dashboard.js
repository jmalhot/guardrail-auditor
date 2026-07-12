const API = "/api/v1";

function riskClass(score) {
  if (score >= 75) return "risk-critical";
  if (score >= 50) return "risk-high";
  if (score >= 25) return "risk-medium";
  if (score > 0) return "risk-low";
  return "risk-pass";
}

function riskLabel(score) {
  if (score >= 75) return "Critical";
  if (score >= 50) return "High";
  if (score >= 25) return "Medium";
  if (score > 0) return "Low";
  return "Pass";
}

function badgeClass(severity) {
  return `badge badge-${severity.toLowerCase()}`;
}

async function fetchJSON(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

async function loadDashboard() {
  const stats = await fetchJSON(`${API}/dashboard/stats`);
  const score = stats.latest_risk_score ?? 0;

  document.getElementById("risk-score").textContent = score.toFixed(1);
  document.getElementById("risk-score").className = `risk-score ${riskClass(score)}`;
  document.getElementById("risk-label").textContent = riskLabel(score);
  document.getElementById("risk-label").className = `risk-label ${riskClass(score)}`;

  document.getElementById("total-scans").textContent = stats.total_scans;
  document.getElementById("avg-score").textContent = stats.average_risk_score.toFixed(1);
  document.getElementById("total-findings").textContent = stats.total_findings;

  const rb = stats.risk_breakdown;
  const total = rb.critical + rb.high + rb.medium + rb.low + rb.info || 1;
  document.getElementById("bar-critical").style.flex = rb.critical || 0;
  document.getElementById("bar-high").style.flex = rb.high || 0;
  document.getElementById("bar-medium").style.flex = rb.medium || 0;
  document.getElementById("bar-low").style.flex = rb.low || 0;
  document.getElementById("bar-info").style.flex = rb.info || 0;

  document.getElementById("legend-critical").textContent = `Critical (${rb.critical})`;
  document.getElementById("legend-high").textContent = `High (${rb.high})`;
  document.getElementById("legend-medium").textContent = `Medium (${rb.medium})`;
  document.getElementById("legend-low").textContent = `Low (${rb.low})`;

  const tbody = document.getElementById("scans-body");
  tbody.innerHTML = "";
  if (!stats.recent_scans.length) {
    tbody.innerHTML = `<tr><td colspan="5" class="empty">No scans yet. Run a sample scan to get started.</td></tr>`;
    return;
  }

  stats.recent_scans.forEach((scan) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${scan.name}</td>
      <td>${scan.source_type}</td>
      <td><span class="${riskClass(scan.risk_score)}">${scan.risk_score.toFixed(1)}</span></td>
      <td>${scan.findings_count}</td>
      <td><a href="/scans/${scan.id}/view">View</a></td>
    `;
    tbody.appendChild(tr);
  });
}

async function runSampleScan() {
  const btn = document.getElementById("btn-sample-scan");
  btn.disabled = true;
  btn.textContent = "Scanning…";
  try {
    await fetchJSON(`${API}/scans`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: `Sample Scan ${new Date().toLocaleString()}`, source_path: "./samples" }),
    });
    await loadDashboard();
  } catch (e) {
    alert(e.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "Run Sample Scan";
  }
}

async function uploadScan() {
  const fileInput = document.getElementById("file-upload");
  const file = fileInput.files[0];
  if (!file) { alert("Select a file first"); return; }

  const form = new FormData();
  form.append("file", file);
  const name = `Upload: ${file.name}`;

  try {
    await fetchJSON(`${API}/scans/upload?name=${encodeURIComponent(name)}`, {
      method: "POST",
      body: form,
    });
    fileInput.value = "";
    await loadDashboard();
  } catch (e) {
    alert(e.message);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  loadDashboard().catch(console.error);
  document.getElementById("btn-sample-scan").addEventListener("click", runSampleScan);
  document.getElementById("btn-upload").addEventListener("click", uploadScan);
});
