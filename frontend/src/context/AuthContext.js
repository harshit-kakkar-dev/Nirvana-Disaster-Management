import React, { createContext, useContext, useState, useEffect } from "react";
import axios from "axios";

const AuthContext = createContext();

// Attach token from localStorage to every outgoing request. This makes
// state-changing endpoints work from any context without threading the
// token through every call site.
axios.interceptors.request.use((config) => {
  const token = typeof window !== "undefined" ? localStorage.getItem("nirvana_token") : null;
  if (token && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  config.withCredentials = true;
  return config;
});

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  const checkAuth = async () => {
    try {
      const storedToken = localStorage.getItem("nirvana_token");
      const config = {
        withCredentials: true,
        headers: storedToken ? { Authorization: `Bearer ${storedToken}` } : {},
      };
      const res = await axios.get(`${backendUrl}/api/auth/me`, config);
      setUser(res.data);
    } catch (err) {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkAuth();
  }, []);

  const login = async (email, password) => {
    const res = await axios.post(
      `${backendUrl}/api/auth/login`,
      { email, password },
      { withCredentials: true }
    );
    if (res.data?.access_token) {
      localStorage.setItem("nirvana_token", res.data.access_token);
    }
    setUser(res.data);
    return res.data;
  };

  const logout = async () => {
    try {
      await axios.post(`${backendUrl}/api/auth/logout`, {}, { withCredentials: true });
    } catch (e) {
      console.error(e);
    }
    localStorage.removeItem("nirvana_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, checkAuth }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
