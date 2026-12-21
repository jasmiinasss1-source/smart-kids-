/* SmartKids Hub API client connected directly to DRF /api/v1 endpoints */
const API_BASE = "/api/v1";

function getToken() {
  return localStorage.getItem("smartkids_access_token");
}

function getRefreshToken() {
  return localStorage.getItem("smartkids_refresh_token");
}

function saveSession(data) {
  if (data.access) localStorage.setItem("smartkids_access_token", data.access);
  if (data.refresh) localStorage.setItem("smartkids_refresh_token", data.refresh);
  if (data.user) localStorage.setItem("smartkids_user", JSON.stringify(data.user));
}

function clearSession() {
  localStorage.removeItem("smartkids_access_token");
  localStorage.removeItem("smartkids_refresh_token");
  localStorage.removeItem("smartkids_user");
}

async function apiRequest(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = getToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  let response = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (response.status === 401 && getRefreshToken()) {
    const refreshed = await fetch(`${API_BASE}/auth/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh: getRefreshToken() }),
    });
    if (refreshed.ok) {
      const refreshData = await refreshed.json();
      localStorage.setItem("smartkids_access_token", refreshData.access);
      headers["Authorization"] = `Bearer ${refreshData.access}`;
      response = await fetch(`${API_BASE}${path}`, { ...options, headers });
    } else {
      clearSession();
    }
  }

  if (!response.ok) {
    const errBody = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(errBody.detail || JSON.stringify(errBody));
  }
  if (response.status === 204 || response.status === 205) return null;
  return response.json();
}

window.SmartKidsAPI = {
  request: apiRequest,
  saveSession,
  clearSession,
  getToken,
  getUser: () => JSON.parse(localStorage.getItem("smartkids_user") || "null"),
};
