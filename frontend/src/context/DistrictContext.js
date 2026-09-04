import React, { createContext, useContext, useState, useEffect } from "react";
import axios from "axios";

const DistrictContext = createContext();

export const DistrictProvider = ({ children }) => {
  const [district, setDistrict] = useState(() => localStorage.getItem("nirvana_district") || "Ernakulam");
  const [districts, setDistricts] = useState([]);
  const [simulationState, setSimulationState] = useState({ is_active: false, step: "BASELINE" });
  const [isEscalating, setIsEscalating] = useState(false);
  const [lastError, setLastError] = useState(null);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || "";

  useEffect(() => {
    localStorage.setItem("nirvana_district", district);
  }, [district]);

  const fetchDistricts = async () => {
    try {
      const res = await axios.get(`${backendUrl}/api/districts`);
      setDistricts(res.data);
    } catch (e) {
      setLastError("Unable to load district list. Check backend connectivity.");
    }
  };

  const fetchSimulationState = async () => {
    try {
      const res = await axios.get(`${backendUrl}/api/simulation/state?district=${district}`);
      setSimulationState(res.data);
    } catch (e) {
      // silent — polled every 5s
    }
  };

  useEffect(() => {
    fetchDistricts();
  }, []);

  useEffect(() => {
    fetchSimulationState();
    const timer = setInterval(fetchSimulationState, 5000);
    return () => clearInterval(timer);
  }, [district]);

  const escalateDisaster = async () => {
    setIsEscalating(true);
    setLastError(null);
    try {
      const res = await axios.post(`${backendUrl}/api/simulation/escalate?district=${district}`);
      await fetchSimulationState();
      return res.data;
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Escalation failed.";
      setLastError(`Escalation error: ${detail}`);
      throw e;
    } finally {
      setIsEscalating(false);
    }
  };

  const resetSimulation = async () => {
    setIsEscalating(true);
    setLastError(null);
    try {
      const res = await axios.post(`${backendUrl}/api/simulation/reset?district=${district}`);
      await fetchSimulationState();
      return res.data;
    } catch (e) {
      const detail = e.response?.data?.detail || e.message || "Reset failed.";
      setLastError(`Reset error: ${detail}`);
      throw e;
    } finally {
      setIsEscalating(false);
    }
  };

  return (
    <DistrictContext.Provider
      value={{
        district,
        setDistrict,
        districts,
        simulationState,
        isEscalating,
        escalateDisaster,
        resetSimulation,
        fetchSimulationState,
        lastError,
        setLastError,
      }}
    >
      {children}
    </DistrictContext.Provider>
  );
};

export const useDistrict = () => useContext(DistrictContext);
