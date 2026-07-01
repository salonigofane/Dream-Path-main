import { formatDate } from "../utils/formatters";

function VaultEmptyState({ onNavigate }) {
  return (
    <section className="panel empty-panel">
      <p className="eyebrow">Progress Vault</p>
      <h2>Track saved progress, upcoming milestones, and historical analyses.</h2>
      <p className="supporting-copy">
        Generate a roadmap and save progress to turn this into a persistent learner dashboard.
      </p>
      <button type="button" className="primary-button" onClick={() => onNavigate("/planner")}>
        Create First Roadmap
      </button>
    </section>
  );
}

export default function VaultPage({
  history,
  progress,
  result,
  progressBusy,
  progressInfo,
  onToggleMilestone,
  onSaveProgress,
  onNavigate
}) {
  const activeProgress = progress || result?.progress || null;

  if (!history.length && !activeProgress) {
    return <VaultEmptyState onNavigate={onNavigate} />;
  }

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Progress Vault</p>
            <h2>Saved momentum across analyses and milestones</h2>
          </div>
          {result ? (
            <div className="action-group">
              <button type="button" className="ghost-button" onClick={() => onNavigate("/command-center")}>
                Open Command Center
              </button>
              <button type="button" className="ghost-button" onClick={() => onNavigate("/toolkit")}>
                Open Toolkit
              </button>
            </div>
          ) : null}
        </div>
      </section>

      <section className="dashboard-grid">
        <div className="content-stack">
          {activeProgress ? (
            <section className="panel">
              <div className="section-head">
                <div>
                  <p className="eyebrow">Milestone Tracker</p>
                  <h2>{activeProgress.summary?.completion_percent || 0}% completed</h2>
                </div>
                <span className="status-chip">
                  {activeProgress.summary?.completed || 0}/{activeProgress.summary?.total || 0} done
                </span>
              </div>

              <div className="two-column-layout">
                <article className="resource-card">
                  <p className="mini-label">Next milestone</p>
                  <h3>{activeProgress.summary?.next_milestone || "Everything completed"}</h3>
                  <p className="muted">Last updated {formatDate(activeProgress.updated_at)}</p>
                </article>
                <article className="resource-card">
                  <p className="mini-label">Sync status</p>
                  <h3>{progressBusy ? "Saving..." : "Ready"}</h3>
                  <p className="muted">Persist your latest milestone changes back to the backend.</p>
                </article>
              </div>

              <div className="progress-list">
                {(activeProgress.milestones || []).map((milestone) => (
                  <article key={milestone.id} className={milestone.completed ? "progress-card completed" : "progress-card"}>
                    <label className="progress-row">
                      <input
                        type="checkbox"
                        checked={Boolean(milestone.completed)}
                        onChange={() => onToggleMilestone?.(milestone.id)}
                      />
                      <div>
                        <p className="mini-label">{milestone.phase_title}</p>
                        <h3>{milestone.title}</h3>
                        <p className="muted">Due by {formatDate(milestone.due_date)}</p>
                      </div>
                    </label>
                  </article>
                ))}
              </div>

              {progressInfo ? <p className="progress-message">{progressInfo}</p> : null}

              <button
                type="button"
                className="primary-button"
                disabled={Boolean(progressBusy) || !activeProgress.milestones?.length}
                onClick={() => onSaveProgress?.()}
              >
                {progressBusy ? "Saving progress..." : "Save Progress"}
              </button>
            </section>
          ) : null}
        </div>

        <div className="content-stack">
          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Saved History</p>
                <h2>{history.length} roadmap snapshots</h2>
              </div>
            </div>

            {history.length ? (
              <div className="history-list single-column-history">
                {history.map((entry, index) => (
                  <article key={`${entry.dream_role}-${entry.created_at}-${index}`} className="history-card">
                    <p className="mini-label">{entry.dream_role}</p>
                    <h3>{entry.current_role || "Career Explorer"}</h3>
                    <p className="muted">{formatDate(entry.created_at)}</p>
                    <strong>{entry.analysis?.scores?.readiness_score || 0}% readiness</strong>
                    <div className="chip-wrap compact-chip-wrap">
                      <span className="chip neutral">{entry.roadmap?.duration_weeks || 0} weeks</span>
                      <span className="chip neutral">{entry.market_insights?.opportunity_label || "Market insight"}</span>
                    </div>
                  </article>
                ))}
              </div>
            ) : (
              <div className="empty-card">
                <p>Sign in and analyze a role to start building history.</p>
              </div>
            )}
          </section>
        </div>
      </section>
    </div>
  );
}
