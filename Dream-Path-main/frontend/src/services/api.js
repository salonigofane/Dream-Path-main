const API_BASE = "http://127.0.0.1:5000/api";

async function request(path, options = {}, token = "") {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {})
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Something went wrong.");
  }
  return data;
}

export const api = {
  getHealth() {
    return request("/health");
  },
  getRoles() {
    return request("/catalog/roles");
  },
  getResources() {
    return request("/catalog/resources");
  },
  getCertifications() {
    return request("/catalog/certifications");
  },
  analyzeCareer(payload, token) {
    return request(
      "/career/analyze",
      {
        method: "POST",
        body: JSON.stringify(payload)
      },
      token
    );
  },
  register(payload) {
    return request("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  login(payload) {
    return request("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  getHistory(email) {
    const query = email ? `?email=${encodeURIComponent(email)}` : "";
    return request(`/history${query}`);
  },
  getProgress(email, dreamRole, token) {
    const query = `?email=${encodeURIComponent(email)}&dream_role=${encodeURIComponent(dreamRole)}`;
    return request(`/progress${query}`, {}, token);
  },
  saveProgress(payload, token) {
    return request(
      "/progress",
      {
        method: "POST",
        body: JSON.stringify(payload)
      },
      token
    );
  },

  // ── Firebase Auth ──────────────────────────────────────────────────
  verifyFirebaseToken(idToken) {
    return request("/auth/verify", {
      method: "POST",
      body: JSON.stringify({ id_token: idToken })
    });
  },

  // ── User Profile ───────────────────────────────────────────────────
  getProfile(email, token) {
    const query = email ? `?email=${encodeURIComponent(email)}` : "";
    return request(`/user/profile${query}`, {}, token);
  },
  updateProfile(payload, token) {
    return request(
      "/user/profile",
      {
        method: "PUT",
        body: JSON.stringify(payload)
      },
      token
    );
  },

  // ── Standalone Endpoints ───────────────────────────────────────────
  analyzeSkillGap(payload) {
    return request("/analysis/skill-gap", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  generateRoadmap(payload) {
    return request("/roadmap/generate", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  getRecommendedResources(dreamRole, skills = "") {
    const params = new URLSearchParams({ dream_role: dreamRole });
    if (skills) params.set("skills", skills);
    return request(`/recommend/resources?${params.toString()}`);
  },
  optimizeResume(payload) {
    return request("/resume/optimize", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  generateInterviewQuestions(dreamRole, options = {}) {
    const params = new URLSearchParams({ dream_role: dreamRole });
    if (options.experienceLevel) params.set("experience_level", options.experienceLevel);
    if (options.technologies) params.set("technologies", options.technologies);
    if (options.skills) params.set("skills", options.skills);
    return request(`/interview/generate?${params.toString()}`);
  }
};
