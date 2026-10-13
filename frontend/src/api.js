import axios from "axios";

export const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
});

// Request interceptor: add Authorization Bearer token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("sentinel_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

// Response interceptor: redirect to login on 401
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem("sentinel_token");
      localStorage.removeItem("sentinel_user");
      if (window.location.pathname !== "/") {
        window.location.href = "/";
      }
    }
    return Promise.reject(error);
  }
);

export const fetchAlerts = async () => {
  const res = await apiClient.get("/alerts");
  return res.data;
};

export const fetchStats = async () => {
  const res = await apiClient.get("/stats");
  return res.data;
};

export const fetchHealingStatus = async () => {
  const res = await apiClient.get("/healing/status");
  return res.data;
};

export const toggleHealingModule = async (module, enabled) => {
  const res = await apiClient.post("/healing/toggle", { module, enabled });
  return res.data;
};

export const executeHealing = async (alertId) => {
  const res = await apiClient.post(`/healing/execute/${alertId}`);
  return res.data;
};

export const createEventStream = (onEvent, onError) => {
  const token = localStorage.getItem("sentinel_token");
  if (!token) return null;

  const url = `${API_BASE}/events/stream?token=${encodeURIComponent(token)}`;
  const eventSource = new EventSource(url);

  eventSource.addEventListener("stats", (e) => {
    try {
      onEvent("stats", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE stats:", err);
    }
  });

  eventSource.addEventListener("initial_alerts", (e) => {
    try {
      onEvent("initial_alerts", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE initial_alerts:", err);
    }
  });

  eventSource.addEventListener("alert", (e) => {
    try {
      onEvent("alert", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE alert:", err);
    }
  });

  eventSource.addEventListener("alert_grouped", (e) => {
    try {
      onEvent("alert_grouped", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE alert_grouped:", err);
    }
  });

  eventSource.addEventListener("alert_updated", (e) => {
    try {
      onEvent("alert_updated", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE alert_updated:", err);
    }
  });

  eventSource.addEventListener("log", (e) => {
    try {
      onEvent("log", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE log:", err);
    }
  });

  eventSource.addEventListener("healing_executed", (e) => {
    try {
      onEvent("healing_executed", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE healing_executed:", err);
    }
  });

  eventSource.addEventListener("healing_config", (e) => {
    try {
      onEvent("healing_config", JSON.parse(e.data));
    } catch (err) {
      console.error("Failed to parse SSE healing_config:", err);
    }
  });

  eventSource.onerror = (err) => {
    if (onError) onError(err);
  };

  return eventSource;
};

export default apiClient;
