import React, { useState } from "react";
import { Navigate } from "react-router-dom";
import axios from "axios";
import { AuthContext } from "./auth-context-instance";

import { API_BASE } from "../api";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("sentinel_token"));
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem("sentinel_user");
    return savedUser ? JSON.parse(savedUser) : null;
  });

  const login = async (username, password) => {
    const res = await axios.post(`${API_BASE}/login`, {
      user: username,
      password: password
    });

    if (res.data && res.data.token) {
      const authToken = res.data.token;
      const userData = { username, role: "admin" };
      localStorage.setItem("sentinel_token", authToken);
      localStorage.setItem("sentinel_user", JSON.stringify(userData));
      setToken(authToken);
      setUser(userData);
      return { success: true };
    }
    throw new Error("No token returned by authentication gateway");
  };

  const logout = () => {
    localStorage.removeItem("sentinel_token");
    localStorage.removeItem("sentinel_user");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ token, user, isAuthenticated: !!token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function ProtectedRoute({ children }) {
  const token = localStorage.getItem("sentinel_token");
  if (!token) {
    return <Navigate to="/" replace />;
  }
  return children;
}
