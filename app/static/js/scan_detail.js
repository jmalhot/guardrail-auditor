const API = "/api/v1";

function badgeClass(severity) {
  return `badge badge-${severity.toLowerCase()}`;
}

async function loadScanDetail(scanId) {
  const res = await fetch(`${API}/scans/${scanId}`);
  if (!res.ok) throw new Error("Scan not found");
  const scan = await res.json();

  document.getElementById("scan-title").textContent = scan.name;
  document.getElementById("scan-meta").textContent =
    `${scan.source_type} · ${scan.files_scanned} file(s) · ${new Date(scan.created_at).toLocaleString()}`;

  const score = scan.risk_score;
  const scoreEl = document.getElementById("detail-score");
  scoreEl.textContent = score.toFixed(1);

  const findingsEl = document.getElementById("findings-list");
  findingsEl.innerHTML = "";

  if (!scan.findings.length) {
    findingsEl.innerHTML = `<div class="empty">No security findings — configuration looks clean.</div>`;
    return;
  }

  scan.findings.forEach((f) => {
    const div = document.createElement("div");
    div.className = `finding-detail ${f.severity}`;
    div.innerHTML = `
      <h4>${f.title} <span class="${badgeClass(f.severity)}">${f.severity}</span></h4>
      <p>${f.description}</p>
      <p><strong>${f.resource_type}</strong> · ${f.resource_name} · ${f.file_path}${f.line_number ? `:${f.line_number}` : ""}</p>
      <p class="remediation">Remediation: ${f.remediation}</p>
    `;
    findingsEl.appendChild(div);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const scanId = window.SCAN_ID;
  loadScanDetail(scanId).catch((e) => {
    document.getElementById("findings-list").innerHTML = `<div class="empty">${e.message}</div>`;
  });
});
