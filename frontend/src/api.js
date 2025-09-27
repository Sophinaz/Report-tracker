// Simple wrapper around fetch for your backend API.
// Assumes backend at same origin (CRA proxy) or use full URL.

const BASE = "";

function authHeaders() {
  const token = localStorage.getItem("access_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path, opts = {}) {
  const headers = opts.headers || {};
  const merged = { ...headers, ...authHeaders() };
  const res = await fetch(BASE + path, { ...opts, headers: merged });
  if (!res.ok) {
    const txt = await res.text();
    let json;
    try {
      json = JSON.parse(txt);
    } catch (e) {
      const error = new Error(txt || res.statusText);
      error.status = res.status;
      throw error;
    }
    // Add status code to the error object
    json.status = res.status;
    throw json;
  }
  return res.json();
}

export async function register(username, password) {
  return request("/api/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
}

export async function login(username, password) {
  return request("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
}

export async function getMe() {
  return request("/api/me");
}

export async function getUsers() {
  return request("/api/admin/users");
}

export async function createUser(userData) {
  return request("/api/admin/users", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(userData),
  });
}

export async function updateUser(userId, data) {
  return request(`/api/admin/users/${userId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function authFetch(url, opts = {}) {
  const token = localStorage.getItem("access_token");
  return fetch(url, {
    ...opts,
    headers: {
      "Content-Type": "application/json",
      ...(opts.headers || {}),
      Authorization: `Bearer ${token}`,
    },
  }).then(async (r) => {
    const ct = r.headers.get("content-type") || "";
    const body = ct.includes("application/json") ? await r.json() : await r.text();
    if (!r.ok) {
      throw (typeof body === "object" ? body : { msg: body || r.statusText });
    }
    return body;
  }).catch(error => {
    if (error.name === 'AbortError') {
      throw { msg: 'Request timed out. The report generation is taking longer than expected. Please try again.' };
    }
    throw error;
  });
}

export const runReport = (payload = {}) => {
  // Create an AbortController for timeout handling
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 300000); // 5 minute timeout
  
  return authFetch("/api/admin/run-report", { 
    method: "POST", 
    body: JSON.stringify(payload),
    signal: controller.signal
  }).finally(() => {
    clearTimeout(timeoutId);
  });
};

export const listReports = () =>
  authFetch("/api/admin/reports");

export const getReportById = (id) =>
  authFetch(`/api/admin/reports/${id}`);

export const assignReport = (report_id, team_id) =>
  authFetch("/api/admin/assign-report", { method: "POST", body: JSON.stringify({ report_id, team_id }) });

export const getMyReport = () =>
  authFetch("/api/report");

