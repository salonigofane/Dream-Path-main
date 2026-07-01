import ProfileForm from "../components/ProfileForm";

export default function PlannerPage({
  profileForm,
  roles,
  loading,
  onChange,
  onSubmit,
  onLoadSample,
  sampleProfiles
}) {
  return (
    <section className="planner-layout">
      <ProfileForm
        form={profileForm}
        roles={roles}
        loading={loading}
        onChange={onChange}
        onSubmit={onSubmit}
        onLoadSample={onLoadSample}
        sampleProfiles={sampleProfiles}
      />

      <div className="content-stack">
        <section className="panel accent-panel">
          <div className="section-head">
            <div>
              <p className="eyebrow">Planning Notes</p>
              <h2>What this workflow now covers</h2>
            </div>
          </div>
          <div className="status-list">
            <article className="status-item">
              <span className="status-dot online" />
              <div>
                <h3>Functional coverage</h3>
                <p className="muted">Career analysis, roadmap generation, progress tracking, interview prep, and resume support.</p>
              </div>
            </article>
            <article className="status-item">
              <span className="status-dot online" />
              <div>
                <h3>Customer journey</h3>
                <p className="muted">The workflow now starts in Planner and branches cleanly into dedicated follow-up pages.</p>
              </div>
            </article>
            <article className="status-item">
              <span className="status-dot online" />
              <div>
                <h3>Persistence</h3>
                <p className="muted">Draft inputs and the latest analysis stay in local storage even if the page refreshes.</p>
              </div>
            </article>
          </div>
        </section>

        <section className="panel">
          <div className="section-head">
            <div>
              <p className="eyebrow">Recommended Flow</p>
              <h2>How users move through the product</h2>
            </div>
          </div>
          <div className="feature-grid single-column-grid">
            <article className="feature-card">
              <p className="mini-label">Step 1</p>
              <h3>Choose a role and fill the intake form</h3>
              <p>Use a preset persona or customize every field for the target role and timeline.</p>
            </article>
            <article className="feature-card">
              <p className="mini-label">Step 2</p>
              <h3>Review the command center</h3>
              <p>Read readiness scoring, market opportunity, roadmap phases, and milestone progress.</p>
            </article>
            <article className="feature-card">
              <p className="mini-label">Step 3</p>
              <h3>Move into execution tools</h3>
              <p>Polish the resume, practice interview answers, and pick a project or certification plan.</p>
            </article>
          </div>
        </section>
      </div>
    </section>
  );
}
