const state = {
  accessToken: null,
  refreshToken: null,
  user: null,
};

const loginOverlay = document.getElementById("loginOverlay");
const loginForm = document.getElementById("loginForm");
const loginError = document.getElementById("loginError");
const logoutBtn = document.getElementById("logoutBtn");
const refreshBtn = document.getElementById("refreshBtn");
const ingestSample = document.getElementById("ingestSample");
const incidentForm = document.getElementById("incidentForm");
const incidentError = document.getElementById("incidentError");
const userRole = document.getElementById("userRole");
const chartRange = document.getElementById("chartRange");
const exportCsv = document.getElementById("exportCsv");
const userList = document.getElementById("userList");
const userAdminError = document.getElementById("userAdminError");
const userAdminPanel = document.getElementById("userAdminPanel");
const createUserForm = document.getElementById("createUserForm");
const createUserError = document.getElementById("createUserError");
const newUsername = document.getElementById("newUsername");
const newPassword = document.getElementById("newPassword");
const newRole = document.getElementById("newRole");
const auditList = document.getElementById("auditList");

let lastAlerts = [];

function setClock() {
  const now = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  document.getElementById("clock").textContent = `${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`;
}
setInterval(setClock, 1000);
setClock();

function authHeaders() {
  return state.accessToken ? { Authorization: `Bearer ${state.accessToken}` } : {};
}

async function refreshAccessToken() {
  if (!state.refreshToken) return false;
  const resp = await fetch("/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: state.refreshToken }),
  });

  if (!resp.ok) return false;

  const data = await resp.json();
  state.accessToken = data.access_token;
  state.refreshToken = data.refresh_token;
  state.user = data.user;
  persistTokens();
  userRole.textContent = state.user.role;
  return true;
}

async function authFetch(url, options = {}) {
  const headers = { "Content-Type": "application/json", ...authHeaders(), ...(options.headers || {}) };
  let resp = await fetch(url, { ...options, headers });
  if (resp.status === 401) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      const retryHeaders = { "Content-Type": "application/json", ...authHeaders(), ...(options.headers || {}) };
      resp = await fetch(url, { ...options, headers: retryHeaders });
    } else {
      showLogin();
      throw new Error("Unauthorized");
    }
  }
  return resp;
}

function showLogin() {
  loginOverlay.style.display = "flex";
}

function hideLogin() {
  loginOverlay.style.display = "none";
}

function persistTokens() {
  localStorage.setItem("soc_access", state.accessToken || "");
  localStorage.setItem("soc_refresh", state.refreshToken || "");
}

async function login(username, password) {
  loginError.textContent = "";
  const resp = await fetch("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });

  if (!resp.ok) {
    loginError.textContent = "Invalid credentials";
    return;
  }

  const data = await resp.json();
  state.accessToken = data.access_token;
  state.refreshToken = data.refresh_token;
  state.user = data.user;
  persistTokens();
  userRole.textContent = data.user.role;
  hideLogin();
  await loadDashboard();
}

async function logout() {
  if (state.refreshToken) {
    await fetch("/auth/logout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: state.refreshToken }),
    });
  }
  state.accessToken = null;
  state.refreshToken = null;
  state.user = null;
  persistTokens();
  showLogin();
}

async function loadDashboard() {
  const alertsResp = await authFetch("/ingest/alerts");
  const alerts = await alertsResp.json();

  const incidentsResp = await authFetch("/incidents/");
  const incidents = await incidentsResp.json();

  lastAlerts = alerts || [];
  renderAlerts(alerts || []);
  renderIncidents(incidents || []);
  renderKPIs(alerts || [], incidents || []);
  renderAlertPicker(alerts || []);
  drawThreatChart(alerts || []);
  await loadUsers();
}

function renderAlerts(alerts) {
  const container = document.getElementById("alertsList");
  container.innerHTML = "";
  if (!alerts.length) {
    container.innerHTML = "<div class='meta'>No alerts yet. Ingest a sample to start.</div>";
    return;
  }

  alerts.slice(-5).reverse().forEach((a) => {
    const sev = (a.severity || "low").toLowerCase();
    const row = document.createElement("div");
    row.className = "alert-row";
    row.innerHTML = `
      <div>
        <div><strong>${a.signature}</strong> on ${a.host}</div>
        <div class="meta">${a.source} · ${new Date(a.timestamp).toLocaleString()}</div>
      </div>
      <div class="sev ${sev}">${sev.toUpperCase()}</div>
    `;
    container.appendChild(row);
  });
}

function renderAlertPicker(alerts) {
  const picker = document.getElementById("alertPicker");
  picker.innerHTML = "";
  if (!alerts.length) {
    picker.innerHTML = "<div class='meta'>Ingest an alert to link it.</div>";
    return;
  }

  alerts.slice(-8).reverse().forEach((a) => {
    const item = document.createElement("label");
    item.className = "checkbox-item";
    item.innerHTML = `<input type="checkbox" value="${a.id}" /> ${a.signature} (${a.host})`;
    picker.appendChild(item);
  });
}

function renderIncidents(incidents) {
  const container = document.getElementById("incidentsList");
  container.innerHTML = "";
  if (!incidents.length) {
    container.innerHTML = "<div class='meta'>No incidents created.</div>";
    return;
  }

  incidents.slice(-5).reverse().forEach((i) => {
    const row = document.createElement("div");
    row.className = "incident-row";
    row.innerHTML = `
      <div>
        <div><strong>${i.title}</strong></div>
        <div class="meta">${i.severity} · ${i.status}</div>
      </div>
      <div class="meta">${new Date(i.created_at).toLocaleDateString()}</div>
    `;
    container.appendChild(row);
  });
}

function renderKPIs(alerts, incidents) {
  const high = alerts.filter((a) => (a.severity || "").toLowerCase() === "high").length;
  const hosts = new Set(alerts.map((a) => a.host));
  document.getElementById("kpiAlerts").textContent = alerts.length;
  document.getElementById("kpiIncidents").textContent = incidents.length;
  document.getElementById("kpiHigh").textContent = high;
  document.getElementById("kpiCorr").textContent = hosts.size ? Math.round(alerts.length / hosts.size) : "--";
}

function getRangeHours() {
  const stored = localStorage.getItem("soc_range");
  if (stored) return Number(stored);
  return Number(chartRange.value || 24);
}

function filterAlertsByRange(alerts) {
  const rangeHours = getRangeHours();
  const rangeMs = rangeHours * 60 * 60 * 1000;
  const now = Date.now();
  return alerts.filter((a) => now - new Date(a.timestamp).getTime() <= rangeMs);
}

function drawThreatChart(alerts) {
  const canvas = document.getElementById("threatChart");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const filtered = filterAlertsByRange(alerts);
  const buckets = Array.from({ length: 12 }, () => 0);
  const now = Date.now();
  const rangeHours = getRangeHours();
  const bucketMs = (rangeHours * 60 * 60 * 1000) / buckets.length;

  filtered.forEach((a) => {
    const t = new Date(a.timestamp).getTime();
    const diff = Math.floor((now - t) / bucketMs);
    if (diff >= 0 && diff < buckets.length) buckets[buckets.length - 1 - diff] += 1;
  });

  const max = Math.max(1, ...buckets);
  const padding = 16;
  const w = canvas.width - padding * 2;
  const h = canvas.height - padding * 2;

  ctx.strokeStyle = "#223246";
  ctx.lineWidth = 1;
  ctx.strokeRect(padding, padding, w, h);

  ctx.beginPath();
  buckets.forEach((v, i) => {
    const x = padding + (w / (buckets.length - 1)) * i;
    const y = padding + h - (v / max) * h;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = "#22e3a3";
  ctx.lineWidth = 2;
  ctx.stroke();
}

async function loadUsers() {
  if (!state.user || state.user.role !== "Lead") {
    userAdminPanel.style.display = "none";
    return;
  }
  userAdminPanel.style.display = "block";
  userAdminError.textContent = "";

  const resp = await authFetch("/auth/users");
  if (!resp.ok) {
    userAdminError.textContent = "Unable to load users.";
    return;
  }
  const users = await resp.json();
  renderUsers(users);
  await loadAudit();
}

function renderUsers(users) {
  userList.innerHTML = "";
  users.forEach((u) => {
    const row = document.createElement("div");
    row.className = "admin-row";
    row.innerHTML = `
      <div>${u.username}</div>
      <select data-user="${u.username}">
        <option ${u.role === "Tier-1" ? "selected" : ""}>Tier-1</option>
        <option ${u.role === "Tier-2" ? "selected" : ""}>Tier-2</option>
        <option ${u.role === "Lead" ? "selected" : ""}>Lead</option>
      </select>
      <button class="ghost" data-save="${u.username}">Update</button>
    `;
    userList.appendChild(row);
  });
}

async function loadAudit() {
  const resp = await authFetch("/auth/audit");
  if (!resp.ok) {
    auditList.innerHTML = "<div class='meta'>Unable to load audit log.</div>";
    return;
  }
  const entries = await resp.json();
  renderAudit(entries);
}

function renderAudit(entries) {
  auditList.innerHTML = "";
  if (!entries.length) {
    auditList.innerHTML = "<div class='meta'>No audit events yet.</div>";
    return;
  }
  entries.slice(0, 8).forEach((e) => {
    const row = document.createElement("div");
    row.className = "audit-row";
    row.innerHTML = `
      <div class="audit-meta">${new Date(e.created_at).toLocaleString()}</div>
      <div>${e.actor} · ${e.action}</div>
      <div class="audit-meta">${e.target} ${e.detail || ""}</div>
    `;
    auditList.appendChild(row);
  });
}

loginForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();
  login(username, password);
});

logoutBtn.addEventListener("click", () => {
  logout();
});

refreshBtn.addEventListener("click", loadDashboard);

chartRange.addEventListener("change", () => {
  localStorage.setItem("soc_range", chartRange.value);
  drawThreatChart(lastAlerts);
});

exportCsv.addEventListener("click", () => {
  const rows = filterAlertsByRange(lastAlerts);
  if (!rows.length) return;
  const headers = ["id", "source", "timestamp", "host", "severity", "signature", "mitre_technique"];
  const csv = [
    headers.join(","),
    ...rows.map((a) => headers.map((h) => JSON.stringify(a[h] ?? "")).join(",")),
  ].join("\n");

  const blob = new Blob([csv], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "soc-alerts.csv";
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
});

ingestSample.addEventListener("click", async () => {
  const sample = {
    source: "EDR",
    timestamp: new Date().toISOString(),
    host: `host-${Math.floor(Math.random() * 10)}`,
    severity: ["low", "medium", "high"][Math.floor(Math.random() * 3)],
    signature: "Suspicious PowerShell",
    mitre_technique: "T1059",
    raw: { process: "powershell.exe", cmdline: "encoded command" },
  };

  await authFetch("/ingest/alert", {
    method: "POST",
    body: JSON.stringify(sample),
  });

  await loadDashboard();
});

incidentForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  incidentError.textContent = "";
  const title = document.getElementById("incidentTitle").value.trim();
  const severity = document.getElementById("incidentSeverity").value;
  const alertIds = Array.from(document.querySelectorAll("#alertPicker input:checked")).map((el) => el.value);

  if (!alertIds.length) {
    incidentError.textContent = "Select at least one alert.";
    return;
  }

  const resp = await authFetch("/incidents/create", {
    method: "POST",
    body: JSON.stringify({ title, severity, alert_ids: alertIds }),
  });

  if (!resp.ok) {
    incidentError.textContent = "Not authorized to create incident.";
    return;
  }

  await loadDashboard();
});

userList.addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-save]");
  if (!btn) return;
  const username = btn.getAttribute("data-save");
  const select = userList.querySelector(`select[data-user="${username}"]`);
  const role = select.value;

  const resp = await authFetch(`/auth/users/${encodeURIComponent(username)}/role`, {
    method: "PATCH",
    body: JSON.stringify({ role }),
  });

  if (!resp.ok) {
    userAdminError.textContent = "Failed to update role.";
    return;
  }
  userAdminError.textContent = "Role updated.";
  await loadUsers();
});

createUserForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  createUserError.textContent = "";
  const username = newUsername.value.trim();
  const password = newPassword.value.trim();
  const role = newRole.value;

  if (!username || !password) {
    createUserError.textContent = "Username and password required.";
    return;
  }

  const resp = await authFetch("/auth/users", {
    method: "POST",
    body: JSON.stringify({ username, password, role }),
  });

  if (!resp.ok) {
    createUserError.textContent = "Failed to create user.";
    return;
  }

  newUsername.value = "";
  newPassword.value = "";
  newRole.value = "Tier-1";
  await loadUsers();
});

const storedAccess = localStorage.getItem("soc_access");
const storedRefresh = localStorage.getItem("soc_refresh");
if (storedAccess && storedRefresh) {
  state.accessToken = storedAccess;
  state.refreshToken = storedRefresh;
  const storedRange = localStorage.getItem("soc_range");
  if (storedRange) chartRange.value = storedRange;
  hideLogin();
  refreshAccessToken().then(() => loadDashboard());
} else {
  showLogin();
}

