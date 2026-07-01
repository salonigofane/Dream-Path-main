export default function ProfileForm({ form, roles, loading, onChange, onSubmit, onLoadSample, sampleProfiles = [] }) {
  return (
    <section className="panel form-panel">
      <div className="section-head">
        <div>
          <p className="eyebrow">Career Planner</p>
          <h2>Design a roadmap around a real target role</h2>
        </div>
        {sampleProfiles[0] ? (
          <button type="button" className="ghost-button" onClick={() => onLoadSample(sampleProfiles[0].form)}>
            Quick Start
          </button>
        ) : null}
      </div>

      {sampleProfiles.length ? (
        <div className="preset-grid">
          {sampleProfiles.map((sample) => (
            <button
              key={sample.id}
              type="button"
              className="preset-card"
              onClick={() => onLoadSample(sample.form)}
            >
              <strong>{sample.label}</strong>
              <span>{sample.blurb}</span>
            </button>
          ))}
        </div>
      ) : null}

      <div className="form-grid">
        <label>
          <span>Dream Role</span>
          <input
            list="role-options"
            name="dream_role"
            value={form.dream_role}
            onChange={onChange}
            placeholder="AI / ML Engineer"
          />
          <datalist id="role-options">
            {roles.map((role) => (
              <option key={role.slug} value={role.title} />
            ))}
          </datalist>
        </label>

        <label>
          <span>Current Role</span>
          <input
            name="current_role"
            value={form.current_role}
            onChange={onChange}
            placeholder="Student, Intern, Junior Developer"
          />
        </label>

        <label>
          <span>Years of Experience</span>
          <input
            type="number"
            min="0"
            step="0.5"
            name="experience_years"
            value={form.experience_years}
            onChange={onChange}
          />
        </label>

        <label>
          <span>Education</span>
          <input
            name="education"
            value={form.education}
            onChange={onChange}
            placeholder="Bachelor of Technology"
          />
        </label>

        <label>
          <span>Timeline in Weeks</span>
          <input
            type="number"
            min="8"
            max="36"
            name="timeline_weeks"
            value={form.timeline_weeks}
            onChange={onChange}
          />
        </label>

        <label>
          <span>Email for History</span>
          <input
            type="email"
            name="email"
            value={form.email}
            onChange={onChange}
            placeholder="Optional if logged out"
          />
        </label>

        <label className="full-width">
          <span>Skills</span>
          <textarea
            name="skills"
            value={form.skills}
            onChange={onChange}
            placeholder="Python, React, MongoDB, Machine Learning"
            rows="3"
          />
        </label>

        <label className="full-width">
          <span>Certifications</span>
          <textarea
            name="certifications"
            value={form.certifications}
            onChange={onChange}
            placeholder="Google Data Analytics, AWS Cloud Practitioner"
            rows="2"
          />
        </label>

        <label className="full-width">
          <span>Interests</span>
          <textarea
            name="interests"
            value={form.interests}
            onChange={onChange}
            placeholder="NLP, Full Stack, Data Visualization"
            rows="2"
          />
        </label>

        <label className="full-width">
          <span>Experience Highlights</span>
          <textarea
            name="experience_highlights"
            value={form.experience_highlights}
            onChange={onChange}
            placeholder="Write one achievement per line"
            rows="4"
          />
        </label>

        <label className="full-width">
          <span>Career Goal Summary</span>
          <textarea
            name="bio"
            value={form.bio}
            onChange={onChange}
            placeholder="Share what kind of work you want to do and why."
            rows="3"
          />
        </label>

        <label className="full-width">
          <span>Current Resume Text</span>
          <textarea
            name="resume_text"
            value={form.resume_text}
            onChange={onChange}
            placeholder="Paste your current resume to get ATS suggestions."
            rows="6"
          />
        </label>

        <label className="full-width">
          <span>Target Job Description</span>
          <textarea
            name="target_job_description"
            value={form.target_job_description}
            onChange={onChange}
            placeholder="Paste a target job post for keyword and resume matching."
            rows="6"
          />
        </label>
      </div>

      <button type="button" className="primary-button" disabled={loading} onClick={onSubmit}>
        {loading ? "Generating roadmap..." : "Generate DreamPath Roadmap"}
      </button>
    </section>
  );
}
