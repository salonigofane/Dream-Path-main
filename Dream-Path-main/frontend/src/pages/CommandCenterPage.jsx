import { Fragment } from "react";

import { formatDate } from "../utils/formatters";

function MetricCard({ label, value, tone, hint }) {
  return (
    <article className={`metric-card ${tone}`}>
      <p>{label}</p>
      <strong>{value}</strong>
      <span>{hint}</span>
    </article>
  );
}

function HistorySection({ history }) {
  if (!history?.length) {
    return null;
  }

  return (
    <section className="panel">
      <div className="section-head">
        <div>
          <p className="eyebrow">Roadmap History</p>
          <h2>Recent saved analyses</h2>
        </div>
      </div>

      <div className="history-list">
        {history.slice(0, 4).map((entry, index) => (
          <article key={`${entry.dream_role}-${entry.created_at}-${index}`} className="history-card">
            <p className="mini-label">{entry.dream_role}</p>
            <h3>{entry.current_role || "Career Explorer"}</h3>
            <p className="muted">{formatDate(entry.created_at)}</p>
            <strong>{entry.analysis?.scores?.readiness_score || 0}% ready</strong>
          </article>
        ))}
      </div>
    </section>
  );
}

function EmptyState({ history, onNavigate }) {
  return (
    <div className="page-stack">
      <section className="panel empty-panel">
        <p className="eyebrow">Command Center</p>
        <h2>Generate your first roadmap to unlock the analysis workspace.</h2>
        <p className="supporting-copy">
          This page becomes the operational view for readiness scores, market signals, timeline
          execution, and milestone tracking.
        </p>
        <button type="button" className="primary-button" onClick={() => onNavigate("/planner")}>
          Open Planner
        </button>
      </section>
      <HistorySection history={history} />
    </div>
  );
}

export default function CommandCenterPage({
  loading,
  result,
  history,
  progress,
  progressBusy,
  progressInfo,
  onToggleMilestone,
  onSaveProgress,
  onNavigate
}) {
  if (!result) {
    return <EmptyState history={history} onNavigate={onNavigate} />;
  }

  const { analysis, roadmap, market_insights } = result;
  const activeProgress = progress || result.progress || null;
  const weeks = Array.from({ length: roadmap.duration_weeks }, (_, index) => index + 1);

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Command Center</p>
            <h2>{analysis.role.title}</h2>
          </div>
          <div className="action-group">
            <span className="status-chip">{loading ? "Refreshing..." : "Latest analysis ready"}</span>
            <button type="button" className="ghost-button" onClick={() => onNavigate("/toolkit")}>
              Open Toolkit
            </button>
            <button type="button" className="ghost-button" onClick={() => onNavigate("/vault")}>
              Open Vault
            </button>
          </div>
        </div>
        <p className="supporting-copy">{analysis.summary}</p>

        <div className="metrics-grid">
          <MetricCard
            label="Readiness"
            value={`${analysis.scores.readiness_score}%`}
            tone="tone-a"
            hint="Overall launch confidence"
          />
          <MetricCard
            label="Skill Match"
            value={`${analysis.scores.skill_match_score}%`}
            tone="tone-b"
            hint="Current overlap with target role"
          />
          <MetricCard
            label="Experience"
            value={`${analysis.scores.experience_score}%`}
            tone="tone-c"
            hint="Measured against expected role depth"
          />
          <MetricCard
            label="Market Alignment"
            value={`${analysis.scores.market_alignment_score}%`}
            tone="tone-d"
            hint="Role-language and intent similarity"
          />
        </div>
      </section>

      <section className="dashboard-grid">
        <div className="content-stack">
          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Market Intelligence</p>
                <h2>{market_insights.opportunity_label || "Role opportunity snapshot"}</h2>
              </div>
              <span className="score-pill">{market_insights.opportunity_score || 0}% fit</span>
            </div>

            <div className="metrics-grid metrics-grid-two">
              <MetricCard
                label="Demand Index"
                value={`${market_insights.demand_index || 0}/100`}
                tone="tone-b"
                hint="Relative hiring momentum"
              />
              <MetricCard
                label="Remote Share"
                value={`${market_insights.remote_share_percent || 0}%`}
                tone="tone-d"
                hint="Remote-friendly openings"
              />
            </div>

            <div className="two-column-layout">
              <div className="resume-box">
                <h3>Top Locations</h3>
                <div className="chip-wrap">
                  {(market_insights.top_locations || []).map((location) => (
                    <span key={location} className="chip neutral">
                      {location}
                    </span>
                  ))}
                </div>

                <h3>Trend Keywords</h3>
                <div className="chip-wrap">
                  {(market_insights.trend_keywords || []).map((keyword) => (
                    <span key={keyword} className="chip positive">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>

              <div className="resume-box">
                <h3>Action Plan</h3>
                <ul className="flat-list">
                  {(market_insights.action_plan || []).map((action) => (
                    <li key={action}>{action}</li>
                  ))}
                </ul>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Skill Strategy</p>
                <h2>Strengths, gaps, and next wins</h2>
              </div>
            </div>

            <div className="two-column-layout">
              <div className="resume-box">
                <h3>Strengths</h3>
                <div className="chip-wrap">
                  {analysis.strengths.length ? (
                    analysis.strengths.map((skill) => (
                      <span key={skill} className="chip positive">
                        {skill}
                      </span>
                    ))
                  ) : (
                    <p className="muted">No confirmed strengths yet. Start with the roadmap below.</p>
                  )}
                </div>
              </div>

              <div className="resume-box">
                <h3>Focus Areas</h3>
                <div className="chip-wrap">
                  {analysis.focus_areas.map((skill) => (
                    <span key={skill} className="chip neutral">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="skill-gap-list">
              {analysis.skill_gap.missing_skills.map((item) => (
                <article key={item.skill} className="skill-gap-card">
                  <div className="skill-gap-topline">
                    <h3>{item.skill}</h3>
                    <span className={item.priority === "High" ? "priority-badge high" : "priority-badge"}>
                      {item.priority}
                    </span>
                  </div>
                  <p>{item.reason}</p>
                </article>
              ))}
            </div>
          </section>
        </div>

        <div className="content-stack">
          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Progress Tracker</p>
                <h2>Milestones and accountability</h2>
              </div>
              <span className="status-chip">
                {(activeProgress?.summary || {}).completed || 0}/{(activeProgress?.summary || {}).total || 0} done
              </span>
            </div>

            <div className="two-column-layout">
              <article className="resource-card">
                <p className="mini-label">Completion</p>
                <h3>{(activeProgress?.summary || {}).completion_percent || 0}%</h3>
                <p className="muted">Next: {(activeProgress?.summary || {}).next_milestone || "All milestones completed"}</p>
              </article>
              <article className="resource-card">
                <p className="mini-label">Last Sync</p>
                <h3>{formatDate(activeProgress?.updated_at)}</h3>
                <p className="muted">Save progress so the workspace stays up to date across sessions.</p>
              </article>
            </div>

            <div className="progress-list">
              {(activeProgress?.milestones || []).map((milestone) => (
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
              disabled={Boolean(progressBusy) || !activeProgress?.milestones?.length}
              onClick={() => onSaveProgress?.()}
            >
              {progressBusy ? "Saving progress..." : "Save Progress"}
            </button>
          </section>
        </div>
      </section>

      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Roadmap Generator</p>
            <h2>{roadmap.duration_weeks}-week execution plan</h2>
          </div>
        </div>

        <div className="gantt-grid" style={{ gridTemplateColumns: `220px repeat(${roadmap.duration_weeks}, minmax(18px, 1fr))` }}>
          <div className="gantt-label header">Phase</div>
          {weeks.map((week) => (
            <div key={week} className="gantt-head">
              {week}
            </div>
          ))}

          {roadmap.timeline.map((phase, rowIndex) => (
            <Fragment key={phase.title}>
              <div className="gantt-label">{phase.title}</div>
              {weeks.map((week) => {
                const active = week >= phase.start_week && week <= phase.end_week;
                return (
                  <div
                    key={`${phase.title}-${week}`}
                    className={`gantt-cell ${active ? `active row-${(rowIndex % 4) + 1}` : ""}`}
                  />
                );
              })}
            </Fragment>
          ))}
        </div>

        <div className="timeline-grid">
          {roadmap.timeline.map((phase) => (
            <article key={phase.title} className="timeline-card">
              <p className="mini-label">
                Week {phase.start_week} to {phase.end_week}
              </p>
              <h3>{phase.title}</h3>
              <p className="muted">
                {formatDate(phase.start_date)} to {formatDate(phase.end_date)}
              </p>
              <div className="chip-wrap">
                {phase.focus.map((item) => (
                  <span key={item} className="chip neutral">
                    {item}
                  </span>
                ))}
              </div>
              <ul className="flat-list">
                {phase.outcomes.map((outcome) => (
                  <li key={outcome}>{outcome}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>

        <div className="calendar-list">
          {roadmap.calendar_events.map((event) => (
            <article key={`${event.date}-${event.title}`} className="calendar-card">
              <p className="mini-label">{formatDate(event.date)}</p>
              <h3>{event.title}</h3>
              <p>{event.description}</p>
            </article>
          ))}
        </div>
      </section>

      <HistorySection history={history} />
    </div>
  );
}
