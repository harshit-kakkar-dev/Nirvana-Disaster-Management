import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { DistrictProvider } from "./context/DistrictContext";
import Navbar from "./components/Navbar";
import PortalSelector from "./pages/PortalSelector";
import ControlRoom from "./pages/ControlRoom";
import FieldResponder from "./pages/FieldResponder";
import CitizenPortal from "./pages/CitizenPortal";
import DataSources from "./pages/DataSources";
import ImpactAnalysis from "./pages/ImpactAnalysis";
import Login from "./pages/Login";

const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#090A0F] flex items-center justify-center text-[#94A3B8] font-mono">
        Verifying security clearance...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // If not authorized for this specific admin portal, redirect to appropriate role portal
    if (user.role === "responder") return <Navigate to="/responder" replace />;
    return <Navigate to="/citizen" replace />;
  }

  return children;
};

function AppRoutes() {
  return (
    <div className="min-h-screen bg-[#090A0F] flex flex-col font-sans">
      <Navbar />
      <main className="flex-1">
        <Routes>
          // <Route path="/" element={<PortalSelector />} />
          <Route path="/" element={<CitizenPortal />} />
          <Route path="/login" element={<Login />} />
          <Route
            path="/control-room"
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <ControlRoom />
              </ProtectedRoute>
            }
          />
          <Route
            path="/responder"
            element={
              <ProtectedRoute allowedRoles={["admin", "responder"]}>
                <FieldResponder />
              </ProtectedRoute>
            }
          />
          <Route path="/citizen" element={<CitizenPortal />} />
          <Route path="/data-sources" element={<DataSources />} />
          <Route path="/impact-analysis" element={<ImpactAnalysis />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <DistrictProvider>
          <AppRoutes />
        </DistrictProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
