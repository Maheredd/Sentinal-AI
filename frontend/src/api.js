import axios from "axios";

const API_URL = "http://localhost:8000";

export const fetchAlerts = async () => {
  try {
    const res = await axios.get(`${API_URL}/alerts`);
    return res.data;
  } catch (error) {
    console.error("API Error:", error);
    return []; // Return empty array on error to prevent crashes
  }
};

export const fetchHealingStatus = async () => {
  try {
    const res = await axios.get(`${API_URL}/healing/status`);
    return res.data;
  } catch (error) {
    console.error("Healing Status Error:", error);
    return null;
  }
};

export const toggleHealingModule = async (module, enabled) => {
  try {
    const res = await axios.post(`${API_URL}/healing/toggle`, { module, enabled });
    return res.data;
  } catch (error) {
    console.error("Healing Toggle Error:", error);
    return null;
  }
};
