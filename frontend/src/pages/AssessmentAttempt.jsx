import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import apiClient from "../api/client";
import { levelClasses } from "./Assessments";

/** Renders text, turning `backtick` segments into inline code. */
export function RichText({ text }) {
  return text.split("`").map((part, i) =>
    i % 2 === 1 ? (
      <code key={i} className="bg-slate-100 text-slate-800 px-1 rounded text-[0.9em]">
        {part}
      </code>
    ) : (
      <span key={i}>{part}</span>
    )
  );
}

const LETTERS = ["A", "B", "C", "D"];

export function QuizView({ attempt, answers, onSelect, onSubmit, submitting, error }) {
  const answered = Object.keys(answers).length;
  const total = attempt.questions.length;

  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        <Link to="/assessments" className="text-sm text-slate-500 hover:text-slate-700">
          ← All assessments
        </Link>

        <div className="mt-4 mb-6 flex items-end justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-800">{attempt.skill} assessment</h1>
            <p className="text-slate-500 text-sm">Pick one answer per question. You'll see explanations after you submit.</p>
          </div>
          <span className="text-sm font-medium text-slate-600 whitespace-nowrap">
            {answered} of {total} answered
          </span>
        </div>

        <div className="w-full bg-slate-200 rounded-full h-1.5 mb-6">
          <div className="h-1.5 rounded-full bg-blue-600 transition-all" style={{ width: `${(answered / total) * 100}%` }} />
        </div>

        <div className="space-y-5">
          {attempt.questions.map((question, index) => (
            <div key={question.question_id} className="bg-white rounded-2xl shadow-sm p-6">
              <p className="text-xs text-slate-400 mb-1">
                Question {index + 1} · {question.topic}
              </p>
              <p className="font-medium text-slate-800 mb-4">
                <RichText text={question.question} />
              </p>
              <div className="space-y-2">
                {question.options.map((option, optionIndex) => {
                  const selected = answers[question.question_id] === optionIndex;
                  return (
                    <button
                      key={optionIndex}
                      type="button"
                      onClick={() => onSelect(question.question_id, optionIndex)}
                      className={`w-full text-left flex gap-3 items-start border rounded-lg px-4 py-3 text-sm transition ${
                        selected
                          ? "border-blue-500 bg-blue-50 text-slate-900"
                          : "border-slate-200 hover:border-blue-300 text-slate-700"
                      }`}
                    >
                      <span
                        className={`shrink-0 w-6 h-6 rounded-full text-xs font-semibold flex items-center justify-center ${
                          selected ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-500"
                        }`}
                      >
                        {LETTERS[optionIndex]}
                      </span>
                      <span>
                        <RichText text={option} />
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-600 text-sm rounded-lg p-3 mt-5">{error}</div>
        )}

        <button
          onClick={onSubmit}
          disabled={submitting}
          className="w-full mt-6 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-3 rounded-lg transition"
        >
          {submitting ? "Grading..." : "Submit answers"}
        </button>
      </div>
    </div>
  );
}

export function ResultView({ attempt, onRetake, retaking, error }) {
  const result = attempt.result;
  const scoreColor =
    result.score_percent >= 80 ? "text-green-600" : result.score_percent >= 60 ? "text-amber-600" : "text-red-500";

  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        <Link to="/assessments" className="text-sm text-slate-500 hover:text-slate-700">
          ← All assessments
        </Link>

        <div className="bg-white rounded-2xl shadow-sm p-8 mt-4 mb-5 text-center">
          <p className="text-sm text-slate-500 mb-1">{attempt.skill} assessment</p>
          <div className={`text-6xl font-extrabold ${scoreColor}`}>{result.score_percent}%</div>
          <p className="text-slate-500 text-sm mt-2">
            {result.correct_count} of {result.total} correct
          </p>
          <span className={`inline-block mt-3 text-sm font-medium border rounded-full px-3 py-1 ${levelClasses(result.level)}`}>
            {result.level}
          </span>
        </div>

        {(result.strengths.length > 0 || result.needs_work.length > 0) && (
          <div className="grid sm:grid-cols-2 gap-4 mb-5">
            <div className="bg-white rounded-2xl shadow-sm p-5">
              <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-wide mb-3">Strengths</h2>
              {result.strengths.length === 0 ? (
                <p className="text-sm text-slate-400">No topic at 80% or above yet.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {result.strengths.map((topic) => (
                    <span key={topic} className="bg-green-50 text-green-700 text-sm px-3 py-1 rounded-full">
                      ✓ {topic}
                    </span>
                  ))}
                </div>
              )}
            </div>
            <div className="bg-white rounded-2xl shadow-sm p-5">
              <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-wide mb-3">Needs work</h2>
              {result.needs_work.length === 0 ? (
                <p className="text-sm text-slate-400">No weak topics. Nice work.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {result.needs_work.map((topic) => (
                    <span key={topic} className="bg-amber-50 text-amber-700 text-sm px-3 py-1 rounded-full">
                      {topic}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        <div className="bg-white rounded-2xl shadow-sm p-6 mb-5">
          <h2 className="text-lg font-semibold text-slate-800 mb-4">By topic</h2>
          <div className="space-y-4">
            {Object.entries(result.by_topic).map(([topic, score]) => (
              <div key={topic}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-slate-600">{topic}</span>
                  <span className="font-medium text-slate-800">
                    {score.correct}/{score.total}
                  </span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-2">
                  <div className="h-2 rounded-full bg-blue-500" style={{ width: `${score.percent}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <h2 className="text-lg font-semibold text-slate-800 mb-3">Review your answers</h2>
        <div className="space-y-4">
          {result.review.map((item, index) => (
            <div key={item.question_id} className="bg-white rounded-2xl shadow-sm p-6">
              <div className="flex justify-between items-start gap-3 mb-3">
                <p className="font-medium text-slate-800">
                  {index + 1}. <RichText text={item.question} />
                </p>
                <span
                  className={`shrink-0 text-xs font-medium px-2 py-0.5 rounded-full ${
                    item.is_correct ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"
                  }`}
                >
                  {item.is_correct ? "Correct" : item.selected_index === null ? "Unanswered" : "Incorrect"}
                </span>
              </div>

              <div className="space-y-2">
                {item.options.map((option, optionIndex) => {
                  const isCorrect = optionIndex === item.correct_index;
                  const isYours = optionIndex === item.selected_index;
                  let style = "border-slate-200 text-slate-600";
                  let note = "";
                  if (isCorrect) {
                    style = "border-green-300 bg-green-50 text-green-900";
                    note = "Correct answer";
                  } else if (isYours) {
                    style = "border-red-300 bg-red-50 text-red-900";
                    note = "Your answer";
                  }
                  return (
                    <div key={optionIndex} className={`flex gap-3 items-start border rounded-lg px-4 py-2.5 text-sm ${style}`}>
                      <span className="font-semibold">{LETTERS[optionIndex]}</span>
                      <span className="flex-1">
                        <RichText text={option} />
                      </span>
                      {note && <span className="text-xs font-medium whitespace-nowrap">{note}</span>}
                      {isCorrect && isYours && <span className="text-xs font-medium whitespace-nowrap">(you)</span>}
                    </div>
                  );
                })}
              </div>

              {item.selected_index === null && (
                <p className="text-xs text-slate-400 mt-2">You didn't answer this question.</p>
              )}

              <div className="mt-3 bg-slate-50 rounded-lg p-3 text-sm text-slate-600">
                <span className="font-medium text-slate-700">Why: </span>
                <RichText text={item.explanation} />
              </div>
            </div>
          ))}
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-600 text-sm rounded-lg p-3 mt-5">{error}</div>
        )}

        <div className="flex gap-3 mt-6">
          <button
            onClick={onRetake}
            disabled={retaking}
            className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-2.5 rounded-lg transition"
          >
            {retaking ? "Opening..." : "Retake this assessment"}
          </button>
          <Link
            to="/readiness"
            className="flex-1 text-center border border-slate-300 hover:border-blue-300 text-slate-700 font-medium py-2.5 rounded-lg transition"
          >
            See readiness score
          </Link>
        </div>
      </div>
    </div>
  );
}

export default function AssessmentAttempt() {
  const { attemptId } = useParams();
  const navigate = useNavigate();

  const [attempt, setAttempt] = useState(null);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [retaking, setRetaking] = useState(false);

  useEffect(() => {
    setLoading(true);
    setAttempt(null);
    setAnswers({});
    setError("");
    apiClient
      .get(`/assessments/me/attempts/${attemptId}`)
      .then((res) => {
        setAttempt(res.data);
        setLoading(false);
      })
      .catch((err) => {
        setError(
          err.response?.status === 404
            ? "We couldn't find that assessment attempt."
            : "Could not load this assessment. Please try again."
        );
        setLoading(false);
      });
  }, [attemptId]);

  function selectAnswer(questionId, optionIndex) {
    setAnswers((prev) => ({ ...prev, [questionId]: optionIndex }));
  }

  async function submit() {
    const unanswered = attempt.questions.length - Object.keys(answers).length;
    if (unanswered > 0) {
      const ok = window.confirm(
        `${unanswered} question${unanswered === 1 ? " is" : "s are"} unanswered and will count as wrong. Submit anyway?`
      );
      if (!ok) return;
    }

    setSubmitting(true);
    setError("");
    try {
      const res = await apiClient.post(`/assessments/me/attempts/${attemptId}/submit`, { answers });
      setAttempt(res.data);
      window.scrollTo(0, 0);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not submit your answers. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  async function retake() {
    setRetaking(true);
    setError("");
    try {
      const res = await apiClient.post("/assessments/me/start", { skill: attempt.skill });
      navigate(`/assessments/${res.data.attempt_id}`);
      window.scrollTo(0, 0);
    } catch (err) {
      setError("Could not start a new attempt. Please try again.");
    } finally {
      setRetaking(false);
    }
  }

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-slate-500">Loading assessment...</div>;
  }

  if (!attempt) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
        <div className="max-w-md w-full bg-white rounded-2xl shadow-md p-8 text-center">
          <p className="text-amber-600 font-medium mb-2">Can't open this assessment</p>
          <p className="text-slate-500 text-sm mb-6">{error}</p>
          <Link to="/assessments" className="text-blue-600 font-medium hover:underline">
            ← All assessments
          </Link>
        </div>
      </div>
    );
  }

  if (attempt.status === "completed" && attempt.result) {
    return <ResultView attempt={attempt} onRetake={retake} retaking={retaking} error={error} />;
  }

  return (
    <QuizView
      attempt={attempt}
      answers={answers}
      onSelect={selectAnswer}
      onSubmit={submit}
      submitting={submitting}
      error={error}
    />
  );
}
