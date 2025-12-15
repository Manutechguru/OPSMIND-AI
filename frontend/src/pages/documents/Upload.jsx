import React, { useState } from "react";
import axios from "axios";

const API_BASE = "http://127.0.0.1:8000/api";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0] || null);
  };

  const handleUpload = async () => {
    const token = localStorage.getItem("token");

    if (!token) {
      alert("You are not logged in. Please login again.");
      return;
    }

    if (!file) {
      alert("Select a file first");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      setStatus("Uploading...");

      const res = await axios.post(`${API_BASE}/documents/upload-file`, formData, {
        headers: {
          // THIS is critical – Bearer + space + token
          Authorization: `Bearer ${token}`,
          "Content-Type": "multipart/form-data",
        },
      });

      console.log("Upload response:", res.data);
      setStatus("Upload & indexing successful!");
      alert("File uploaded & indexed successfully");
    } catch (err) {
      console.error("Upload error:", err);

      const msg =
        err.response?.data?.detail ||
        err.response?.data?.message ||
        err.message;

      if (err.response?.status === 401) {
        alert(`Invalid / expired token. Login again.\n\n${msg}`);
      } else {
        alert(`Upload failed: ${msg}`);
      }

      setStatus("Upload failed");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h1>Upload Document</h1>
      <input type="file" onChange={handleFileChange} />
      <button onClick={handleUpload} style={{ marginLeft: "10px" }}>
        Upload
      </button>
      {status && <p>{status}</p>}
    </div>
  );
}
