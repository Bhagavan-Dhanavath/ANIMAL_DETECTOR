import React, { useState } from "react";
import axios from "axios";

function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  // ▶️ UPLOAD + AUTO-DETECT
  const handleFileChange = async (e) => {
    const selected = e.target.files[0];
    setFile(selected);

    if (!selected) {
      setPreview(null);
      return;
    }

    // Show preview
    setPreview(URL.createObjectURL(selected));

    // Auto-detect starts here
    setLoading(true);
    const formData = new FormData();
    formData.append("file", selected);

    try {
      const res = await axios.post("http://localhost:5000/detect", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setResult(res.data);

      if (res.data.wild_alert) {
        alert("⚠️ WILD ANIMAL DETECTED!\nEmail Alert Sent!");
        const audio = new Audio("/alarm.mp3");
        audio.play().catch(() => console.log("Audio blocked"));// alarm.mp3 must be inside public/
      }
    } catch (err) {
      console.error(err);
      alert("Error detecting animal. Check backend.");
    }

    setLoading(false);
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        padding: "25px",
        background: "#0a0f1f",
        color: "white",
        fontFamily: "Poppins, sans-serif",
      }}
    >
      <h1 style={{ textAlign: "center", color: "#00e5ff" }}>
        🐾 Wild Animal Detection System
      </h1>

      {/* ---- Upload Box ---- */}
      <div
        style={{
          margin: "auto",
          marginTop: "30px",
          padding: "20px",
          width: "60%",
          background: "rgba(255,255,255,0.08)",
          borderRadius: "12px",
          textAlign: "center",
        }}
      >
        <input
          type="file"
          accept="video/*"
          onChange={handleFileChange}
          style={{ marginBottom: "15px" }}
        />

        {/* Loading indicator */}
        {loading && (
          <p style={{ color: "#00e5ff", fontSize: "18px", marginTop: "10px" }}>
            ⏳ Processing video… Please wait…
          </p>
        )}

        {/* Video Preview */}
        {preview && (
          <div style={{ marginTop: "20px" }}>
            <video
              src={preview}
              controls
              width="100%"
              style={{ borderRadius: "10px" }}
            />
          </div>
        )}
      </div>

      {/* ---- Detection Results ---- */}
      {result && (
        <div
          style={{
            marginTop: "40px",
            padding: "20px",
            background: "rgba(255,255,255,0.08)",
            borderRadius: "12px",
            width: "80%",
            marginLeft: "auto",
            marginRight: "auto",
          }}
        >
          <h2 style={{ color: "#ffca28" }}>Detection Result</h2>

          {/* First entry crossing */}
          {result.first_cross ? (
            <div
              style={{
                padding: "15px",
                background: "rgba(0,0,0,0.4)",
                borderRadius: "10px",
                marginTop: "10px",
              }}
            >
              <h3 style={{ color: "#00e676" }}>
                🐾 Animal Entered Restricted Zone
              </h3>

              <p>
                <b>Animal:</b> {result.first_cross.animal}
              </p>
              <p>
                <b>Entry Time:</b> {result.first_cross.time_sec}s
              </p>
              <p>
                <b>Confidence:</b> {result.first_cross.confidence}%
              </p>

              {result.wild_alert && (
                <p style={{ color: "#ff5252", fontWeight: "bold" }}>
                  ⚠️ Wild Animal Alert Triggered — Email Sent
                </p>
              )}
            </div>
          ) : (
            <p style={{ color: "#bbb" }}>No animal crossed the boundary.</p>
          )}

          {/* Processed Video */}
          {result.processed_video && (
            <div style={{ marginTop: "25px" }}>
              <h3 style={{ color: "#00e5ff" }}>Processed Video</h3>
              <video
                src={`http://localhost:5000${result.processed_video}`}
                controls
                width="100%"
                style={{ borderRadius: "10px" }}
              />
            </div>
          )}
        </div>
      )}

      <footer style={{ marginTop: "50px", textAlign: "center", color: "#888" }}>
        © 2025 Animal Detection System | Designed by Batch 7 🐅
      </footer>
    </div>
  );
}

export default App;
