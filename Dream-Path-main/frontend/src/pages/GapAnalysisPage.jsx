import { useState } from "react";
import { api } from "../services/api";

export default function GapAnalysisPage({ roles, profileForm, globalResult }) {
  const [skills, setSkills] = useState(profileForm?.skills || "");
  const [dreamRole, setDreamRole] = useState(profileForm?.dream_role || "");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [localResult, setLocalResult] = useState(null);

  const result = localResult || globalResult?.analysis;

  async function handleAnalyze(e) {
    e.preventDefault();
    if (!skills || !dreamRole) {
      setError("Please provide both current skills and a target role.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await api.analyzeSkillGap({
        dream_role: dreamRole,
        skills: skills.split(",").map(s => s.trim()).filter(Boolean)
      });
      setLocalResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Skill Evaluation</p>
            <h2>Gap Analysis</h2>
            <p className="supporting-copy">Compare your current skillset against your dream role.</p>
          </div>
        </div>

        <form className="auth-form" onSubmit={handleAnalyze} style={{ maxWidth: "600px", marginTop: "20px" }}>
          <label>
            <span>Target Role</span>
            <select value={dreamRole} onChange={(e) => setDreamRole(e.target.value)} required>
              <option value="" disabled>Select a role...</option>
              {roles.map(r => (
                <option key={r.slug} value={r.title}>{r.title}</option>
              ))}
            </select>
          </label>

          <label>
            <span>Current Skills (comma separated)</span>
            <input
              type="text"
              value={skills}
              onChange={(e) => setSkills(e.target.value)}
              placeholder="e.g. JavaScript, React, Python"
              required
            />
          </label>

          <button type="submit" disabled={loading} className="primary-button">
            {loading ? "Analyzing..." : "Run Gap Analysis"}
          </button>
          {error && <p className="banner error-banner" style={{ marginTop: "1rem" }}>{error}</p>}
        </form>
      </section>

      {result && result.scores && (
        <div className="content-stack">
          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Analysis Results</p>
                <h2>{result.role.title} Match Score: {result.scores.readiness_score}%</h2>
              </div>
            </div>
            
            <div className="status-list">
              <article className="status-item">
                <span className="status-dot online" />
                <div>
                  <h3>Summary</h3>
                  <p className="muted">{result.summary}</p>
                </div>
              </article>
            </div>
          </section>

          <section className="dashboard-grid">
            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Strengths</p>
                  <h2>Matched Skills</h2>
                </div>
              </div>
              <div className="chip-wrap">
                {result.strengths && result.strengths.length > 0 ? (
                  result.strengths.map(skill => (
                    <span key={skill} className="chip positive">{skill}</span>
                  ))
                ) : (
                  <p className="muted">No direct matches found.</p>
                )}
              </div>
            </section>

            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Gaps</p>
                  <h2>Missing Skills</h2>
                </div>
              </div>
              <div className="chip-wrap">
                {result.skill_gap && result.skill_gap.missing_skills && result.skill_gap.missing_skills.length > 0 ? (
                  result.skill_gap.missing_skills.map(item => (
                    <span key={item.skill} className="chip warning">{item.skill}</span>
                  ))
                ) : (
                  <p className="muted">No significant gaps found!</p>
                )}
              </div>
            </section>
          </section>

          {result.focus_areas && result.focus_areas.length > 0 && (
            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Next Steps</p>
                  <h2>Focus Areas</h2>
                </div>
              </div>
              <div className="feature-grid">
                {result.focus_areas.map((area, index) => (
                  <article key={index} className="feature-card">
                    <h3>{area}</h3>
                  </article>
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
