import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import apiClient from "../api/client";

export function levelClasses(level) {
  if (level === "Advanced") return "bg-green-50 text-green-700 border-green-200";
  if (level === "Intermediate") return "bg-amber-50 text-amber-700 border-amber-200";
  return "bg-slate-50 text-slate-600 border-slate-200";
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}

function SkillCard({ skill, startingSkill, onStart }) {
  const busy = startingSkill === skill.skill;
  const label = skill.in_progress_attempt_id ? "Resume" : skill.attempts > 0 ? "Retake" : "Start";

  return (
    <div className="bg-white rounded-2xl shadow-sm p-5 flex flex-col">
      <div className="flex justify-between items-start gap-3">
        <div>
          <h3 className="font-semibold text-slate-800">{skill.skill}</h3>
          <p className="text-xs text-slate-400">{skill.question_count} questions</p>
        </div>
        {skill.best_score !== null && (
          <span className={`text-xs font-medium border rounded-full px-2 py-0.5 ${levelClasses(skill.best_level)}`}>
            {skill.best_level}
          </span>
        )}
      </div>

      <div className="mt-4 flex-1">
        {skill.best_score !== null ? (
          <div>
            <div className="text-3xl font-bold text-slate-800">
              {skill.best_score}
              <span className="text-base text-slate-400 font-medium">%</span>
            </div>
            <p className="text-xs text-slate-400">
              Best score · {skill.attempts} attempt{skill.attempts === 1 ? "" : "s"}
            </p>
          </div>
        ) : skill.in_progress_attempt_id ? (
          <p className="text-sm text-amber-700">You have an unfinished attempt.</p>
        ) : (
          <p className="text-sm text-slate-400">Not attempted yet.</p>
        )}
      </div>

      <button
        onClick={() => onStart(skill.skill)}
        disabled={busy}
        className="mt-4 w-full text-sm bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-2 rounded-lg transition"
      >
        {busy ? "Opening..." : label}
      </button>
    </div>
  );
}

export function AssessmentsView({ overview, startingSkill, onStart, error }) {
  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-2xl font-bold text-slate-800">Skill assessments</h1>
        <p className="text-slate-500 text-sm mb-6">
          Short quizzes that check what you really know. Your best score in each skill your target role needs counts
          towards your{" "}
          <Link to="/readiness" className="text-blue-600 hover:underline">
            readiness score
          </Link>
          .
        </p>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-600 text-sm rounded-lg p-3 mb-5">{error}</div>
        )}

        <div className="grid sm:grid-cols-2 gap-4">
          {overview.skills.map((skill) => (
            <SkillCard key={skill.skill} skill={skill} startingSkill={startingSkill} onStart={onStart} />
          ))}
        </div>

        <h2 className="text-lg font-semibold text-slate-800 mt-8 mb-3">Recent results</h2>
        {overview.history.length === 0 ? (
          <div className="bg-white rounded-2xl shadow-sm p-6 text-sm text-slate-400 text-center">
            No completed assessments yet. Pick a skill above to get started.
          </div>
        ) : (
          <div className="bg-white rounded-2xl shadow-sm divide-y divide-slate-100">
            {overview.history.map((item) => (
              <div key={item.attempt_id} className="flex items-center justify-between gap-3 px-5 py-3">
                <div className="min-w-0">
                  <p className="font-medium text-slate-800">{item.skill}</p>
                  <p className="text-xs text-slate-400">{formatDate(item.completed_at)}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-xs font-medium border rounded-full px-2 py-0.5 ${levelClasses(item.level)}`}>
                    {item.level}
                  </span>
                  <span className="font-bold text-slate-800 w-14 text-right">{item.score_percent}%</span>
                  <Link to={`/assessments/${item.attempt_id}`} className="text-sm text-blue-600 hover:underline">
                    Review
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function Assessments() {
  const navigate = useNavigate();
  const [overview, setOverview] = useState(null);
  const [loadError, setLoadError] = useState("");
  const [startingSkill, setStartingSkill] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiClient
      .get("/assessments/me")
      .then((res) => setOverview(res.data))
      .catch((err) => setLoadError(err.response?.data?.detail || "Could not load assessments."));
  }, []);

  async function start(skill) {
    setStartingSkill(skill);
    setError("");
    try {
      const res = await apiClient.post("/assessments/me/start", { skill });
      navigate(`/assessments/${res.data.attempt_id}`);
    } catch (err) {
      setError("Could not start that assessment. Please try again.");
      setStartingSkill(null);
    }
  }

  if (loadError) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
        <div className="max-w-md w-full bg-white rounded-2xl shadow-md p-8 text-center">
          <p className="text-amber-600 font-medium mb-2">Can't show assessments yet</p>
          <p className="text-slate-500 text-sm mb-6">{loadError}</p>
          <Link to="/dashboard" className="text-blue-600 font-medium hover:underline">
            ← Back to dashboard
          </Link>
        </div>
      </div>
    );
  }

  if (!overview) {
    return <div className="min-h-screen flex items-center justify-center text-slate-500">Loading assessments...</div>;
  }

  if (overview.skills.length === 0) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
        <div className="max-w-md w-full bg-white rounded-2xl shadow-md p-8 text-center text-slate-500 text-sm">
          No assessment questions are available yet. Run{" "}
          <code className="bg-slate-100 px-1 rounded">python3 -m app.seed_questions</code> in the backend folder.
        </div>
      </div>
    );
  }

  return <AssessmentsView overview={overview} startingSkill={startingSkill} onStart={start} error={error} />;
}
