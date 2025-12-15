// src/App.jsx
import { Routes, Route, Navigate } from "react-router-dom";
import Register from "./pages/auth/Register";
import Login from "./pages/auth/Login";
import Upload from "./pages/documents/Upload";
import Ask from "./pages/documents/Ask";

export default function App() {
  return (
    <Routes>
      {/* when user hits "/", kick them to /login */}
      <Route path="/" element={<Navigate to="/login" replace />} />

      <Route path="/register" element={<Register />} />
      <Route path="/login" element={<Login />} />
      <Route path="/upload" element={<Upload />} />
      <Route path="/ask" element={<Ask />} />

      {/* fallback for any unknown route */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}
