const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const firstError =
      data.detail ||
      Object.entries(data)
        .map(([k, v]) => `${k}: ${Array.isArray(v) ? v[0] : v}`)
        .join(" | ") ||
      "Request failed";
    throw new Error(firstError);
  }
  return data;
}

export function loginUser({ email, password }) {
  return request("/api/auth/login/", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function signupStudent({ full_name, email, password, join_code }) {
  return request("/api/auth/signup/", {
    method: "POST",
    body: JSON.stringify({ full_name, email, password, join_code }),
  });
}

export function signupInstitute({ institute_name, full_name, email, password }) {
  return request("/api/auth/institute/signup/", {
    method: "POST",
    body: JSON.stringify({ institute_name, full_name, email, password }),
  });
}