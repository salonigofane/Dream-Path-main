import { formatDate, formatRelativeCount } from "../utils/formatters";

function DashboardMetric({ label, value, hint }) {
  return (
    <article className="metric-card dashboard-metric">
      <p>{label}</p>
      <strong>{value}</strong>
      <span>{hint}</span>
    </article>
  );
}

export default function DashboardPage({
  result,
  history,
  user,
  roles,
  resources,
  certifications,
  health,
  onNavigate,
  onSelectRole,
  onLoadSample,
  sampleProfiles
}) {
  const activeRole = result?.analysis?.role?.title || "Your next target role";
  const readiness = result?.analysis?.scores?.readiness_score || 0;
  const progressSummary = result?.progress?.summary || null;

  return (
    <div className="page-stack">
      <section className="panel hero-panel">
        <div className="hero-copy-block">
          <p className="eyebrow">DreamPath Workspace</p>
          <h1>Build a career platform experience, not just a single analysis screen.</h1>
          <p className="lead">
            Plan a target role, run a structured profile analysis, track milestones, explore
            resources, and keep your interview and resume prep in separate dedicated spaces.
          </p>
        </div>

        <div className="hero-action-row">
          <button type="button" className="primary-button" onClick={() => onNavigate("/planner")}>
            Start a Career Plan
          </button>
          <button type="button" className="ghost-button" onClick={() => onNavigate("/library")}>
            Explore the Library
          </button>
          {result ? (
            <button type="button" className="ghost-button" onClick={() => onNavigate("/command-center")}>
              Open Latest Workspace
            </button>
          ) : null}
        </div>

        <div className="hero-badges">
          <span>{formatRelativeCount(roles.length, "role")}</span>
          <span>{formatRelativeCount(resources.length, "resource")}</span>
          <span>{formatRelativeCount(certifications.length, "certification")}</span>
          <span>{user ? `Signed in as ${user.name}` : "Guest workspace available"}</span>
        </div>
      </section>

      <section className="dashboard-grid">
        <div className="content-stack">
          <section className="metrics-grid metrics-grid-wide">
            <DashboardMetric
              label="Latest Target"
              value={activeRole}
              hint={result ? "Based on your latest workspace" : "Pick one in Planner"}
            />
            <DashboardMetric
              label="Readiness"
              value={`${readiness}%`}
              hint={result ? "Combined skill, experience, and market score" : "Generated after analysis"}
            />
            <DashboardMetric
              label="Milestone Progress"
              value={`${progressSummary?.completion_percent || 0}%`}
              hint={progressSummary?.next_milestone || "No saved milestones yet"}
            />
            <DashboardMetric
              label="Platform Health"
              value={health?.status === "ok" ? "Online" : "Checking"}
              hint={health?.mongo_connected ? "Mongo connected" : "Catalog fallback still works"}
            />
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Customer-Ready Flow</p>
                <h2>Everything important now has its own destination</h2>
              </div>
            </div>

            <div className="feature-grid">
              <article className="feature-card">
                <p className="mini-label">Overview</p>
                <h3>Executive dashboard</h3>
                <p>
                  Start from a clear product-level home screen with system health, active plan,
                  featured roles, and navigation to every major workflow.
                </p>
              </article>
              <article className="feature-card">
                <p className="mini-label">Planner</p>
                <h3>Structured intake</h3>
                <p>
                  Turn profile capture into a focused planning page with sample personas, role
                  selection, and a dedicated roadmap generation flow.
                </p>
              </article>
              <article className="feature-card">
                <p className="mini-label">Command Center</p>
                <h3>Roadmap operations</h3>
                <p>
                  Separate analysis, market signals, roadmap execution, and progress tracking from
                  the rest of the experience so it feels like a real product workspace.
                </p>
              </article>
              <article className="feature-card">
                <p className="mini-label">Toolkit</p>
                <h3>Career execution tools</h3>
                <p>
                  Resume optimization, interview prep, project ideas, certifications, and
                  mentorship now live in one toolkit page rather than being buried at the bottom.
                </p>
              </article>
            </div>
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Featured Roles</p>
                <h2>Jump into a curated role path</h2>
              </div>
              <button type="button" className="ghost-button" onClick={() => onNavigate("/library")}>
                View Full Library
              </button>
            </div>

            <div className="role-card-grid">
              {roles.slice(0, 4).map((role) => (
                <article key={role.slug} className="role-card">
                  <p className="mini-label">{role.domain}</p>
                  <h3>{role.title}</h3>
                  <p className="muted">A ready-made route into a customer-friendly planning workflow.</p>
                  <div className="chip-wrap compact-chip-wrap">
                    <span className="chip neutral">Personalized roadmap</span>
                    <span className="chip neutral">Resume + interview support</span>
                  </div>
                  <button type="button" className="ghost-button" onClick={() => onSelectRole(role.title)}>
                    Plan This Role
                  </button>
                </article>
              ))}
            </div>
          </section>
        </div>

        <div className="content-stack">
          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Sample Journeys</p>
                <h2>Preloaded customer scenarios</h2>
              </div>
            </div>
            <div className="sample-card-list">
              {sampleProfiles.map((sample) => (
                <article key={sample.id} className="sample-card">
                  <p className="mini-label">{sample.label}</p>
                  <p>{sample.blurb}</p>
                  <button type="button" className="ghost-button" onClick={() => onLoadSample(sample.form)}>
                    Load Scenario
                  </button>
                </article>
              ))}
            </div>
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Latest Activity</p>
                <h2>Saved analyses and status</h2>
              </div>
            </div>

            {history.length ? (
              <div className="history-list single-column-history">
                {history.slice(0, 4).map((entry, index) => (
                  <article key={`${entry.dream_role}-${entry.created_at}-${index}`} className="history-card">
                    <p className="mini-label">{entry.dream_role}</p>
                    <h3>{entry.current_role || "Career Explorer"}</h3>
                    <p className="muted">{formatDate(entry.created_at)}</p>
                    <strong>{entry.analysis?.scores?.readiness_score || 0}% readiness</strong>
                  </article>
                ))}
              </div>
            ) : (
              <div className="empty-card">
                <p>No saved analyses yet. Sign in and generate a roadmap to build your history vault.</p>
              </div>
            )}
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Reliability Snapshot</p>
                <h2>Non-functional health checks</h2>
              </div>
            </div>

            <div className="status-list">
              <article className="status-item">
                <span className={health?.status === "ok" ? "status-dot online" : "status-dot"} />
                <div>
                  <h3>API Reachability</h3>
                  <p className="muted">{health?.status === "ok" ? "Healthy and responding" : "Pending first check"}</p>
                </div>
              </article>
              <article className="status-item">
                <span className={health?.mongo_connected ? "status-dot online" : "status-dot warning"} />
                <div>
                  <h3>Data Persistence</h3>
                  <p className="muted">
                    {health?.mongo_connected ? "MongoDB connected for auth, history, and progress." : "Catalog fallback remains available."}
                  </p>
                </div>
              </article>
              <article className="status-item">
                <span className="status-dot online" />
                <div>
                  <h3>Responsive UX</h3>
                  <p className="muted">Every page is now designed to work as a standalone screen on desktop and mobile.</p>
                </div>
              </article>
            </div>
          </section>
        </div>
      </section>
    </div>
  );
}
