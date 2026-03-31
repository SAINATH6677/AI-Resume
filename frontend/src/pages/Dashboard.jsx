import { useState } from "react";
import { resumeAPI } from "../api/axios";

function Dashboard() {
  const [file, setFile] = useState(null);
  const [jd, setJd] = useState("");
  const [result, setResult] = useState(null);

  const handleUpload = async () => {
    const formData = new FormData();
    formData.append("resume", file);
    formData.append("job_description", jd);

    try {
      const res = await resumeAPI.post("/upload_resume", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setResult(res.data["evaluation report"]);
    } catch (err) {
      console.error(err);
      alert("Upload Failed ❌");
    }
  };

  return (
    <div style={{ padding: 40 }}>
      <h2>Upload Resume</h2>

      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <br /><br />

      <textarea
        rows="10"
        cols="50"
        placeholder="Paste Job Description"
        onChange={(e) => setJd(e.target.value)}
      />
      <br /><br />

      <button onClick={handleUpload}>Analyze</button>

      {result && (
        <div style={{ marginTop: 20 }}>
          <h3>Results:</h3>
          <p>Overall Score: {result.overall_score}</p>
          <p>Skill Match: {result.skill_match}</p>
          <p>Experience Match: {result.experience_match}</p>

          <h4>Matched Skills:</h4>
          <p>{result.matched_skills.join(", ")}</p>

          <h4>Missing Skills:</h4>
          <p>{result.missing_skills.join(", ")}</p>
        </div>
      )}
    </div>
  );
}

export default Dashboard;