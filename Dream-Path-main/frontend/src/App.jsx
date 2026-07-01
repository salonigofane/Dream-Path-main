import { startTransition, useEffect, useMemo, useState } from "react";

import AuthPanel from "./components/AuthPanel";
import DashboardPage from "./pages/DashboardPage";
import LibraryPage from "./pages/LibraryPage";
import ProfileForm from "./components/ProfileForm";
import CommandCenterPage from "./pages/CommandCenterPage";
import ToolkitPage from "./pages/ToolkitPage";
import VaultPage from "./pages/VaultPage";
import PlannerPage from "./pages/PlannerPage";
import GapAnalysisPage from "./pages/GapAnalysisPage";
import { useLocation, useNavigate, Routes, Route, Navigate } from "react-router-dom";
import { sampleProfiles } from "./data/sampleProfiles";
import { api } from "./services/api";

const ROUTES = [
  {
    path: "/",
    label: "Overview",
    eyebrow: "Product Dashboard",
    description: "A multi-page command surface for career planning, discovery, and execution."
  },
  {
    path: "/planner",
    label: "Planner",
    eyebrow: "Profile Intake",
    description: "Capture user context, choose a target role, and generate a roadmap."
  },
  {
    path: "/command-center",
    label: "Command Center",
    eyebrow: "Analysis Workspace",
    description: "Track readiness, market signals, roadmap phases, and active milestones."
  },
  {
    path: "/toolkit",
    label: "Toolkit",
    eyebrow: "Execution Tools",
    description: "Resume guidance, interview prep, ranked resources, projects, and mentorship."
  },
  {
    path: "/library",
    label: "Library",
    eyebrow: "Discovery",
    description: "Search roles, certifications, and learning resources before planning."
  },
  {
    path: "/gap-analysis",
    label: "Gap Analysis",
    eyebrow: "Skill Evaluation",
    description: "Compare your current skills with your target role to identify gaps and focus areas."
  },
  {
    path: "/vault",
    label: "Vault",
    eyebrow: "Persistence",
    description: "Saved roadmap history, milestone completion, and workspace continuity."
  }
];

const routeMap = new Map(ROUTES.map((route) => [route.path, route]));

const defaultProfileForm = {
  dream_role: "AI / ML Engineer",
  current_role: "",
  experience_years: "0",
  education: "",
  timeline_weeks: "16",
  email: "",
  skills: "",
  certifications: "",
  interests: "",
  experience_highlights: "",
  bio: "",
  resume_text: "",
  target_job_description: ""
};

const defaultAuthForm = {
  name: "",
  email: "",
  password: ""
};

function getStoredJson(key, fallback) {
  try {
    const value = localStorage.getItem(key);
    return value ? JSON.parse(value) : fallback;
  } catch {
    return fallback;
  }
}

// Router is now handled by react-router-dom

function summarizeProgress(milestones) {
  const total = milestones.length;
  const completed = milestones.filter((item) => item.completed).length;
  return {
    completed,
    total,
    completion_percent: total ? Math.round((completed / total) * 100) : 0,
    next_milestone: milestones.find((item) => !item.completed)?.title || ""
  };
}

export default function App() {
  const location = useLocation();
  const navigateRouter = useNavigate();
  const route = location.pathname;
  const [roles, setRoles] = useState([]);
  const [resources, setResources] = useState([]);
  const [certifications, setCertifications] = useState([]);
  const [health, setHealth] = useState(null);
  const [result, setResult] = useState(() => getStoredJson("dreampath_result", null));
  const [history, setHistory] = useState([]);
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(false);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [progressBusy, setProgressBusy] = useState(false);
  const [authBusy, setAuthBusy] = useState(false);
  const [error, setError] = useState("");
  const [authError, setAuthError] = useState("");
  const [progressInfo, setProgressInfo] = useState("");
  const [authMode, setAuthMode] = useState("register");
  const [profileForm, setProfileForm] = useState(() => {
    const storedForm = getStoredJson("dreampath_profile_form", null);
    const storedUser = getStoredJson("dreampath_user", null);
    if (storedForm) {
      return storedUser?.email ? { ...defaultProfileForm, ...storedForm, email: storedUser.email } : { ...defaultProfileForm, ...storedForm };
    }
    return storedUser?.email ? { ...defaultProfileForm, email: storedUser.email } : defaultProfileForm;
  });
  const [authForm, setAuthForm] = useState(defaultAuthForm);
  const [token, setToken] = useState(() => localStorage.getItem("dreampath_token") || "");
  const [user, setUser] = useState(() => getStoredJson("dreampath_user", null));

  // React Router handles route sync automatically

  useEffect(() => {
    localStorage.setItem("dreampath_profile_form", JSON.stringify(profileForm));
  }, [profileForm]);

  useEffect(() => {
    if (result) {
      localStorage.setItem("dreampath_result", JSON.stringify(result));
    } else {
      localStorage.removeItem("dreampath_result");
    }
  }, [result]);

  useEffect(() => {
    let cancelled = false;

    async function loadCatalog() {
      setCatalogLoading(true);
      try {
        const [rolesData, resourcesData, certificationsData, healthData] = await Promise.all([
          api.getRoles(),
          api.getResources(),
          api.getCertifications(),
          api.getHealth()
        ]);

        if (cancelled) {
          return;
        }

        setRoles(rolesData.roles || []);
        setResources(resourcesData.resources || []);
        setCertifications(certificationsData.certifications || []);
        setHealth(healthData);
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError.message);
        }
      } finally {
        if (!cancelled) {
          setCatalogLoading(false);
        }
      }
    }

    loadCatalog();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!user?.email) {
      return;
    }

    let cancelled = false;

    async function loadHistory() {
      setProfileForm((current) => ({ ...current, email: user.email }));
      try {
        const data = await api.getHistory(user.email);
        if (!cancelled) {
          setHistory(data.records || []);
        }
      } catch {
        if (!cancelled) {
          setHistory([]);
        }
      }
    }

    loadHistory();
    return () => {
      cancelled = true;
    };
  }, [user]);

  useEffect(() => {
    const roleTitle = result?.analysis?.role?.title;
    const email = (profileForm.email || user?.email || "").trim();
    if (!roleTitle || !email) {
      return;
    }

    let cancelled = false;

    async function loadProgress() {
      try {
        const data = await api.getProgress(email, roleTitle, token);
        if (!cancelled && data.progress) {
          setProgress(data.progress);
        }
      } catch {
      }
    }

    loadProgress();
    return () => {
      cancelled = true;
    };
  }, [profileForm.email, result?.analysis?.role?.title, token, user?.email]);

  const routeMeta = routeMap.get(route) || routeMap.get("/");
  const latestProgressSummary = progress?.summary || result?.progress?.summary || null;
  const navItems = useMemo(
    () =>
      ROUTES.map((item) => ({
        ...item,
        isActive: item.path === route
      })),
    [route]
  );

  function navigate(nextRoute) {
    const normalizedRoute = routeMap.has(nextRoute) ? nextRoute : "/";
    if (normalizedRoute === route) {
      return;
    }
    navigateRouter(normalizedRoute);
  }

  function handleProfileChange(event) {
    const { name, value } = event.target;
    setProfileForm((current) => ({ ...current, [name]: value }));
  }

  function handleAuthChange(event) {
    const { name, value } = event.target;
    setAuthForm((current) => ({ ...current, [name]: value }));
  }

  async function handleAnalyze() {
    setLoading(true);
    setError("");
    setProgressInfo("");
    try {
      const data = await api.analyzeCareer(profileForm, token);
      setResult(data);
      setProgress(data.progress || null);

      if (profileForm.email) {
        const historyData = await api.getHistory(profileForm.email);
        setHistory(historyData.records || []);
      }

      navigate("/command-center");
    } catch (analysisError) {
      setError(analysisError.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleAuthSubmit() {
    setAuthBusy(true);
    setAuthError("");
    try {
      const authResponse = authMode === "register" ? await api.register(authForm) : await api.login(authForm);
      setToken(authResponse.token);
      setUser(authResponse.user);
      localStorage.setItem("dreampath_token", authResponse.token);
      localStorage.setItem("dreampath_user", JSON.stringify(authResponse.user));
      setProfileForm((current) => ({ ...current, email: authResponse.user.email }));
      setAuthForm(defaultAuthForm);
    } catch (submitError) {
      setAuthError(submitError.message);
    } finally {
      setAuthBusy(false);
    }
  }

  function handleLogout() {
    localStorage.removeItem("dreampath_token");
    localStorage.removeItem("dreampath_user");
    setToken("");
    setUser(null);
    setHistory([]);
    setProgress(null);
    setProfileForm((current) => ({ ...current, email: "" }));
    navigate("/");
  }

  function handleLoadSample(sample) {
    setProfileForm((current) => ({
      ...current,
      ...sample,
      email: current.email || user?.email || ""
    }));
    navigate("/planner");
  }

  function handleSelectRole(roleTitle) {
    setProfileForm((current) => ({ ...current, dream_role: roleTitle }));
    navigate("/planner");
  }

  function handleToggleMilestone(milestoneId) {
    setProgress((current) => {
      if (!current?.milestones?.length) {
        return current;
      }

      const milestones = current.milestones.map((item) => {
        if (item.id !== milestoneId) {
          return item;
        }

        const completed = !item.completed;
        return {
          ...item,
          completed,
          completed_at: completed ? new Date().toISOString() : null
        };
      });

      return {
        ...current,
        milestones,
        summary: summarizeProgress(milestones),
        updated_at: new Date().toISOString()
      };
    });
  }

  async function handleSaveProgress() {
    if (!progress?.milestones?.length || !result?.analysis?.role?.title) {
      return;
    }

    const email = (profileForm.email || user?.email || "").trim();
    if (!email) {
      setProgressInfo("Add your email to save progress.");
      return;
    }

    setProgressBusy(true);
    setProgressInfo("");
    try {
      const response = await api.saveProgress(
        {
          email,
          dream_role: result.analysis.role.title,
          milestones: progress.milestones
        },
        token
      );
      setProgress(response.progress || progress);
      setProgressInfo("Progress saved successfully.");
    } catch (saveError) {
      setProgressInfo(saveError.message);
    } finally {
      setProgressBusy(false);
    }
  }

  function renderCurrentPage() {
    return (
      <Routes>
        <Route
          path="/planner"
          element={
            <PlannerPage
              profileForm={profileForm}
              roles={roles}
              loading={loading}
              onChange={handleProfileChange}
              onSubmit={handleAnalyze}
              onLoadSample={handleLoadSample}
              sampleProfiles={sampleProfiles}
            />
          }
        />
        <Route
          path="/command-center"
          element={
            <CommandCenterPage
              loading={loading}
              result={result}
              history={history}
              progress={progress}
              progressBusy={progressBusy}
              progressInfo={progressInfo}
              onToggleMilestone={handleToggleMilestone}
              onSaveProgress={handleSaveProgress}
              onNavigate={navigate}
            />
          }
        />
        <Route
          path="/toolkit"
          element={<ToolkitPage result={result} onNavigate={navigate} />}
        />
        <Route
          path="/library"
          element={
            <LibraryPage
              roles={roles}
              resources={resources}
              certifications={certifications}
              onSelectRole={handleSelectRole}
            />
          }
        />
        <Route
          path="/vault"
          element={
            <VaultPage
              history={history}
              progress={progress}
              result={result}
              progressBusy={progressBusy}
              progressInfo={progressInfo}
              onToggleMilestone={handleToggleMilestone}
              onSaveProgress={handleSaveProgress}
              onNavigate={navigate}
            />
          }
        />
        <Route
          path="/gap-analysis"
          element={
            <GapAnalysisPage roles={roles} profileForm={profileForm} globalResult={result} />
          }
        />
        <Route
          path="/"
          element={
            <DashboardPage
              result={result}
              history={history}
              user={user}
              roles={roles}
              resources={resources}
              certifications={certifications}
              health={health}
              onNavigate={navigate}
              onSelectRole={handleSelectRole}
              onLoadSample={handleLoadSample}
              sampleProfiles={sampleProfiles}
            />
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    );
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand-block">
          <p className="eyebrow">DreamPath</p>
          <h1 className="brand-title">Career OS</h1>
          <p className="sidebar-copy">
            A fuller product experience for planning, analysis, skill growth, and execution.
          </p>
        </div>

        <nav className="nav-stack" aria-label="Primary navigation">
          {navItems.map((item) => (
            <button
              key={item.path}
              type="button"
              className={item.isActive ? "nav-link active" : "nav-link"}
              onClick={() => navigate(item.path)}
            >
              <span>{item.label}</span>
              <small>{item.eyebrow}</small>
            </button>
          ))}
        </nav>

        <section className="panel sidebar-panel">
          <p className="mini-label">Workspace Snapshot</p>
          <div className="sidebar-metric">
            <span>Catalog</span>
            <strong>{catalogLoading ? "Loading..." : `${roles.length} roles`}</strong>
          </div>
          <div className="sidebar-metric">
            <span>Latest Readiness</span>
            <strong>{result?.analysis?.scores?.readiness_score || 0}%</strong>
          </div>
          <div className="sidebar-metric">
            <span>Milestone Progress</span>
            <strong>{latestProgressSummary?.completion_percent || 0}%</strong>
          </div>
        </section>

        <AuthPanel
          authMode={authMode}
          authForm={authForm}
          authError={authError}
          busy={authBusy}
          user={user}
          onChange={handleAuthChange}
          onModeChange={setAuthMode}
          onSubmit={handleAuthSubmit}
          onLogout={handleLogout}
        />
      </aside>

      <section className="app-content">
        <header className="topbar panel">
          <div>
            <p className="eyebrow">{routeMeta.eyebrow}</p>
            <h2>{routeMeta.label}</h2>
            <p className="supporting-copy">{routeMeta.description}</p>
          </div>

          <div className="topbar-actions">
            <span className="status-chip">{health?.status === "ok" ? "API online" : "Checking API"}</span>
            <button type="button" className="ghost-button" onClick={() => navigate("/planner")}>
              New Plan
            </button>
            {result ? (
              <button type="button" className="ghost-button" onClick={() => navigate("/command-center")}>
                Latest Analysis
              </button>
            ) : null}
          </div>
        </header>

        {error ? <p className="banner error-banner">{error}</p> : null}

        {renderCurrentPage()}
      </section>
    </main>
  );
}
