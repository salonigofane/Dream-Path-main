export default function AuthPanel({
  authMode,
  authForm,
  authError,
  busy,
  user,
  onChange,
  onModeChange,
  onSubmit,
  onLogout
}) {
  if (user) {
    return (
      <section className="panel auth-panel">
        <p className="eyebrow">Signed In</p>
        <h3>{user.name}</h3>
        <p className="muted">{user.email}</p>
        <p className="supporting-copy">
          Your future analyses will be stored in MongoDB so you can revisit your roadmaps later.
        </p>
        <button type="button" className="ghost-button" onClick={onLogout}>
          Log Out
        </button>
      </section>
    );
  }

  return (
    <section className="panel auth-panel">
      <div className="section-head compact-head">
        <div>
          <p className="eyebrow">Account</p>
          <h2>Save your workspace</h2>
        </div>
      </div>

      <div className="toggle-row">
        <button
          type="button"
          className={authMode === "login" ? "pill active" : "pill"}
          onClick={() => onModeChange("login")}
        >
          Login
        </button>
        <button
          type="button"
          className={authMode === "register" ? "pill active" : "pill"}
          onClick={() => onModeChange("register")}
        >
          Register
        </button>
      </div>

      <div className="form-grid compact-grid">
        {authMode === "register" ? (
          <label>
            <span>Name</span>
            <input name="name" value={authForm.name} onChange={onChange} placeholder="Athal Khan" />
          </label>
        ) : null}

        <label>
          <span>Email</span>
          <input
            type="email"
            name="email"
            value={authForm.email}
            onChange={onChange}
            placeholder="you@example.com"
          />
        </label>

        <label>
          <span>Password</span>
          <input
            type="password"
            name="password"
            value={authForm.password}
            onChange={onChange}
            placeholder="At least 6 characters"
          />
        </label>
      </div>

      {authError ? <p className="error-text">{authError}</p> : null}

      <p className="supporting-copy auth-copy">
        Save roadmap history, resume the latest analysis, and sync milestone progress across sessions.
      </p>

      <button type="button" className="primary-button" disabled={busy} onClick={onSubmit}>
        {busy ? "Please wait..." : authMode === "register" ? "Create Account" : "Sign In"}
      </button>
    </section>
  );
}
