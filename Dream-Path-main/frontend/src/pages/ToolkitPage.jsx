function ToolkitEmptyState({ onNavigate }) {
  return (
    <section className="panel empty-panel">
      <p className="eyebrow">Career Toolkit</p>
      <h2>Generate a roadmap to unlock resume, interview, and resource tools.</h2>
      <p className="supporting-copy">
        This page is designed as a dedicated execution workspace once the user has completed the
        planner flow.
      </p>
      <button type="button" className="primary-button" onClick={() => onNavigate("/planner")}>
        Go to Planner
      </button>
    </section>
  );
}

export default function ToolkitPage({ result, onNavigate }) {
  if (!result) {
    return <ToolkitEmptyState onNavigate={onNavigate} />;
  }

  const { recommendations, resume_optimization, interview_questions } = result;

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Execution Toolkit</p>
            <h2>Resume, interview, and growth assets in one place</h2>
          </div>
          <div className="action-group">
            <button type="button" className="ghost-button" onClick={() => onNavigate("/command-center")}>
              Back to Command Center
            </button>
            <button type="button" className="ghost-button" onClick={() => onNavigate("/vault")}>
              Open Progress Vault
            </button>
          </div>
        </div>

        <div className="metrics-grid metrics-grid-three">
          <article className="metric-card tone-a">
            <p>ATS Score</p>
            <strong>{resume_optimization.ats_score}%</strong>
            <span>Keyword alignment against the target role</span>
          </article>
          <article className="metric-card tone-b">
            <p>Suggested Resources</p>
            <strong>{recommendations.learning_resources.length}</strong>
            <span>Courses, projects, and guided practice options</span>
          </article>
          <article className="metric-card tone-d">
            <p>Interview Categories</p>
            <strong>{interview_questions.categories.length}</strong>
            <span>Structured preparation across technical and behavioral areas</span>
          </article>
        </div>
      </section>

      <section className="toolkit-grid">
        <div className="content-stack">
          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Resume Lab</p>
                <h2>ATS-friendly rewrite support</h2>
              </div>
              <span className="score-pill">{resume_optimization.ats_score}% ATS</span>
            </div>

            <div className="two-column-layout">
              <div className="resume-box">
                <h3>Professional Summary</h3>
                <p>{resume_optimization.optimized_sections.professional_summary}</p>

                <h3>Suggested Skills Section</h3>
                <div className="chip-wrap">
                  {resume_optimization.optimized_sections.skills_section.map((skill) => (
                    <span key={skill} className="chip neutral">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div className="resume-box">
                <h3>Keywords Matched</h3>
                <div className="chip-wrap">
                  {resume_optimization.matched_keywords.length ? (
                    resume_optimization.matched_keywords.map((keyword) => (
                      <span key={keyword} className="chip positive">
                        {keyword}
                      </span>
                    ))
                  ) : (
                    <p className="muted">No strong keyword matches yet.</p>
                  )}
                </div>

                <h3>Keywords To Add</h3>
                <div className="chip-wrap">
                  {resume_optimization.missing_keywords.map((keyword) => (
                    <span key={keyword} className="chip alert">
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="two-column-layout">
              <div className="resume-box">
                <h3>Rewritten Experience Bullets</h3>
                <ul className="flat-list">
                  {resume_optimization.optimized_sections.revised_bullets.map((bullet) => (
                    <li key={bullet}>{bullet}</li>
                  ))}
                </ul>
              </div>
              <div className="resume-box">
                <h3>Improvement Tips</h3>
                <ul className="flat-list">
                  {resume_optimization.improvement_tips.map((tip) => (
                    <li key={tip}>{tip}</li>
                  ))}
                </ul>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Interview Studio</p>
                <h2>Practice pack for the target role</h2>
              </div>
            </div>

            <div className="two-column-layout">
              <div className="resume-box">
                <h3>Prep Plan</h3>
                <ul className="flat-list">
                  {interview_questions.prep_plan.map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ul>
              </div>

              <div className="interview-stack">
                {interview_questions.categories.map((category) => (
                  <article key={category.category} className="interview-card">
                    <p className="mini-label">{category.category}</p>
                    <div className="flat-list" style={{ marginTop: '0.5rem' }}>
                      {category.questions.map((q, qi) => {
                        const questionText = typeof q === 'string' ? q : q.question;
                        const hintText = typeof q === 'object' ? q.hint : null;
                        return (
                          <div key={qi} className="question-item">
                            <p>{questionText}</p>
                            {hintText ? <p className="question-hint">💡 {hintText}</p> : null}
                          </div>
                        );
                      })}
                    </div>
                  </article>
                ))}
              </div>
            </div>
          </section>
        </div>

        <div className="content-stack">
          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Learning Stack</p>
                <h2>Ranked recommendations</h2>
              </div>
            </div>

            <div className="recommendation-column">
              {recommendations.learning_resources.map((resource) => (
                <article key={resource.slug} className="resource-card">
                  <p className="mini-label">
                    {resource.provider} · {resource.type}
                  </p>
                  <h3>{resource.title}</h3>
                  <p>{resource.description}</p>
                  <div className="chip-wrap">
                    {resource.skills?.slice(0, 4).map((skill) => (
                      <span key={skill} className="chip neutral">
                        {skill}
                      </span>
                    ))}
                  </div>
                </article>
              ))}
            </div>
          </section>

          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Proof of Skill</p>
                <h2>Projects and credentials</h2>
              </div>
            </div>

            <div className="recommendation-column">
              {recommendations.project_blueprints.map((project) => (
                <article key={project.title} className="resource-card">
                  <h3>{project.title}</h3>
                  <p>{project.goal}</p>
                  <div className="chip-wrap">
                    {project.skills_to_show.map((skill) => (
                      <span key={skill} className="chip positive">
                        {skill}
                      </span>
                    ))}
                  </div>
                  <ul className="flat-list">
                    {project.deliverables.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </article>
              ))}

              {recommendations.certifications.map((certificate) => (
                <article key={certificate.slug} className="resource-card">
                  <p className="mini-label">{certificate.difficulty}</p>
                  <h3>{certificate.title}</h3>
                  <div className="chip-wrap">
                    {certificate.skills.map((skill) => (
                      <span key={skill} className="chip neutral">
                        {skill}
                      </span>
                    ))}
                  </div>
                </article>
              ))}

              {recommendations.mentorship_tracks.map((track) => (
                <article key={track.title} className="resource-card">
                  <h3>{track.title}</h3>
                  <p>{track.focus}</p>
                </article>
              ))}
            </div>
          </section>
        </div>
      </section>
    </div>
  );
}
