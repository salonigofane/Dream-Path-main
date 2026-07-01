import { useDeferredValue, useMemo, useState } from "react";

export default function LibraryPage({ roles, resources, certifications, onSelectRole }) {
  const [query, setQuery] = useState("");
  const [resourceType, setResourceType] = useState("all");
  const deferredQuery = useDeferredValue(query);
  const normalizedQuery = deferredQuery.trim().toLowerCase();

  const filteredRoles = useMemo(() => {
    return roles.filter((role) => {
      if (!normalizedQuery) {
        return true;
      }

      const haystack = `${role.title} ${role.domain}`.toLowerCase();
      return haystack.includes(normalizedQuery);
    });
  }, [normalizedQuery, roles]);

  const filteredResources = useMemo(() => {
    return resources.filter((resource) => {
      const matchesQuery = !normalizedQuery
        || `${resource.title} ${resource.provider} ${resource.level} ${(resource.skills || []).join(" ")}`
          .toLowerCase()
          .includes(normalizedQuery);

      const matchesType = resourceType === "all" || resource.type === resourceType;
      return matchesQuery && matchesType;
    });
  }, [normalizedQuery, resourceType, resources]);

  const filteredCertifications = useMemo(() => {
    return certifications.filter((certificate) => {
      if (!normalizedQuery) {
        return true;
      }

      return `${certificate.title} ${(certificate.skills || []).join(" ")} ${(certificate.target_roles || []).join(" ")}`
        .toLowerCase()
        .includes(normalizedQuery);
    });
  }, [certifications, normalizedQuery]);

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="section-head">
          <div>
            <p className="eyebrow">Resource Library</p>
            <h2>Browse roles, learning paths, and certifications</h2>
          </div>
        </div>

        <div className="library-toolbar">
          <label className="search-field">
            <span>Search the platform catalog</span>
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search roles, skills, providers, or certifications"
            />
          </label>

          <label className="filter-field">
            <span>Resource type</span>
            <select value={resourceType} onChange={(event) => setResourceType(event.target.value)}>
              <option value="all">All</option>
              <option value="course">Course</option>
              <option value="project">Project</option>
              <option value="practice">Practice</option>
              <option value="playlist">Playlist</option>
            </select>
          </label>
        </div>
      </section>

      <section className="dashboard-grid">
        <div className="content-stack">
          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Role Tracks</p>
                <h2>{filteredRoles.length} roles available</h2>
              </div>
            </div>

            <div className="role-card-grid">
              {filteredRoles.map((role) => (
                <article key={role.slug} className="role-card">
                  <p className="mini-label">{role.domain}</p>
                  <h3>{role.title}</h3>
                  <div className="chip-wrap compact-chip-wrap">
                    <span className="chip neutral">Experience target: {role.experience_target} years</span>
                    <span className="chip neutral">{(role.required_skills || []).length} core skills</span>
                  </div>
                  <p>{role.description}</p>
                  <div className="chip-wrap">
                    {(role.required_skills || []).slice(0, 5).map((skill) => (
                      <span key={skill} className="chip positive">
                        {skill}
                      </span>
                    ))}
                  </div>
                  <button type="button" className="ghost-button" onClick={() => onSelectRole(role.title)}>
                    Use in Planner
                  </button>
                </article>
              ))}
            </div>
          </section>

          <section className="panel accent-panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Learning Resources</p>
                <h2>{filteredResources.length} entries matched</h2>
              </div>
            </div>

            <div className="resource-list-grid">
              {filteredResources.map((resource) => (
                <article key={resource.slug} className="resource-card">
                  <p className="mini-label">
                    {resource.provider} · {resource.type}
                  </p>
                  <h3>{resource.title}</h3>
                  <p>{resource.description}</p>
                  <div className="chip-wrap">
                    <span className="chip neutral">{resource.level}</span>
                    <span className="chip neutral">{resource.duration_weeks} weeks</span>
                  </div>
                  <div className="chip-wrap">
                    {(resource.skills || []).map((skill) => (
                      <span key={skill} className="chip neutral">
                        {skill}
                      </span>
                    ))}
                  </div>
                </article>
              ))}
            </div>
          </section>
        </div>

        <div className="content-stack">
          <section className="panel">
            <div className="section-head">
              <div>
                <p className="eyebrow">Certifications</p>
                <h2>{filteredCertifications.length} role-aligned credentials</h2>
              </div>
            </div>

            <div className="recommendation-column">
              {filteredCertifications.map((certificate) => (
                <article key={certificate.slug} className="resource-card">
                  <p className="mini-label">{certificate.difficulty}</p>
                  <h3>{certificate.title}</h3>
                  <p className="muted">Best fit: {(certificate.target_roles || []).join(", ")}</p>
                  <div className="chip-wrap">
                    {(certificate.skills || []).map((skill) => (
                      <span key={skill} className="chip positive">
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
                <p className="eyebrow">Why This Page Matters</p>
                <h2>Discovery is now a first-class feature</h2>
              </div>
            </div>
            <div className="status-list">
              <article className="status-item">
                <span className="status-dot online" />
                <div>
                  <h3>Searchable catalog</h3>
                  <p className="muted">Users can browse without jumping into the form immediately.</p>
                </div>
              </article>
              <article className="status-item">
                <span className="status-dot online" />
                <div>
                  <h3>Role-to-planner handoff</h3>
                  <p className="muted">Selecting a role feeds directly into the planning workflow.</p>
                </div>
              </article>
              <article className="status-item">
                <span className="status-dot online" />
                <div>
                  <h3>Scalable UX</h3>
                  <p className="muted">The page can grow as more roles and content are added later.</p>
                </div>
              </article>
            </div>
          </section>
        </div>
      </section>
    </div>
  );
}
