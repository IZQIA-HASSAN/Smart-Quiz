import { useEffect, useState } from 'react';

const API = 'http://127.0.0.1:8000/api';

function getToken() {
  return localStorage.getItem('access') || sessionStorage.getItem('access');
}

function logout() {
  ['access', 'refresh'].forEach((k) => {
    localStorage.removeItem(k);
    sessionStorage.removeItem(k);
  });
  window.location.href = '/login';
}

async function apiGet(path) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  });
  if (res.status === 401) {
    // token missing or expired
    logout();
    return null;
  }
  if (!res.ok) throw new Error(String(res.status));
  return res.json();
}

function formatDate(value) {
  if (!value) return '';
  return new Date(value).toLocaleDateString(undefined, {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

export default function StudentDashboard() {
  const [results, setResults] = useState([]);
  const [quizzes, setQuizzes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [resultsError, setResultsError] = useState('');
  const [quizzesError, setQuizzesError] = useState('');

  useEffect(() => {
    if (!getToken()) {
      window.location.href = '/login';
      return;
    }

    async function load() {
      try {
        const data = await apiGet('/student/results/');
        if (data) setResults(data);
      } catch {
        setResultsError('Could not load your results.');
      }

      try {
        const data = await apiGet('/student/quizes/');
        if (data) setQuizzes(data);
      } catch {
        setQuizzesError('The list of available quizzes could not be loaded.');
      }

      setLoading(false);
    }

    load();
  }, []);

  // Numbers for the summary cards
  const taken = results.length;
  const passedCount = results.filter((r) => r.passed).length;
  const average = taken
    ? Math.round(results.reduce((sum, r) => sum + r.percentage, 0) / taken)
    : 0;
  const best = taken ? Math.max(...results.map((r) => r.percentage)) : 0;

  const available = quizzes.filter((q) => q.status !== 'submitted');

  const stats = [
    { label: 'Quizzes taken', value: taken },
    { label: 'Average score', value: taken ? `${average}%` : '-' },
    { label: 'Best score', value: taken ? `${best}%` : '-' },
    { label: 'Passed', value: taken ? `${passedCount} of ${taken}` : '-' },
  ];

  return (
    <div className="min-h-screen bg-lime-50 text-zinc-800">
      {/* Top bar */}
      <header className="bg-zinc-950 text-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <a href="/" className="font-serif text-xl font-bold">
            Smart<span className="text-lime-400">Quiz</span>
          </a>
          <nav className="flex items-center gap-5 text-sm">
            <a href="/student/dashboard" className="font-medium text-lime-400">
              Dashboard
            </a>
            <a href="#results" className="text-zinc-300 hover:text-white">
              Results
            </a>
            <button
              onClick={logout}
              className="rounded border border-zinc-600 px-3 py-1.5 text-zinc-200 hover:border-zinc-400"
            >
              Log out
            </button>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8">
        <h1 className="font-serif text-3xl font-bold text-zinc-950">Student dashboard</h1>
        <p className="mt-1 text-zinc-600">Your quizzes and results in one place.</p>

        {/* Summary */}
        <section className="mt-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
          {stats.map((s) => (
            <div key={s.label} className="rounded-lg border border-zinc-200 bg-white p-4">
              <p className="text-sm text-zinc-500">{s.label}</p>
              <p className="mt-1 text-2xl font-bold text-zinc-950">{loading ? '...' : s.value}</p>
            </div>
          ))}
        </section>

        {/* Available quizzes */}
        <section className="mt-10">
          <h2 className="text-xl font-bold text-zinc-950">Available quizzes</h2>

          {quizzesError && (
            <p className="mt-3 rounded-md border border-zinc-200 bg-white px-4 py-3 text-sm text-zinc-600">
              {quizzesError}
            </p>
          )}

          {!quizzesError && !loading && available.length === 0 && (
            <p className="mt-3 rounded-md border border-zinc-200 bg-white px-4 py-3 text-sm text-zinc-600">
              There are no quizzes for you to take right now.
            </p>
          )}

          <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {available.map((q) => (
              <div key={q.id} className="flex flex-col rounded-lg border border-zinc-200 bg-white p-5">
                <p className="text-xs font-semibold uppercase tracking-wide text-lime-700">
                  {q.quiz_subject}
                </p>
                <h3 className="mt-1 text-lg font-semibold text-zinc-950">{q.title}</h3>
                {q.description && <p className="mt-1 text-sm text-zinc-600">{q.description}</p>}

                <dl className="mt-4 flex gap-6 text-sm">
                  <div>
                    <dt className="text-zinc-500">Time</dt>
                    <dd className="font-medium text-zinc-900">{q.duration_minutes} min</dd>
                  </div>
                  <div>
                    <dt className="text-zinc-500">Marks</dt>
                    <dd className="font-medium text-zinc-900">{q.quiz_marks}</dd>
                  </div>
                </dl>

                <a
                  href={`/student/quiz/${q.id}`}
                  className="mt-5 inline-block rounded-md bg-lime-400 px-4 py-2 text-center text-sm font-semibold text-zinc-950 hover:bg-lime-300"
                >
                  {q.status === 'in_progress' ? 'Continue quiz' : 'Start quiz'}
                </a>
              </div>
            ))}
          </div>
        </section>

        {/* Results */}
        <section id="results" className="mt-10">
          <h2 className="text-xl font-bold text-zinc-950">Your results</h2>

          {resultsError && (
            <p className="mt-3 rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              {resultsError}
            </p>
          )}

          {!resultsError && !loading && results.length === 0 && (
            <p className="mt-3 rounded-md border border-zinc-200 bg-white px-4 py-3 text-sm text-zinc-600">
              You haven't submitted any quizzes yet.
            </p>
          )}

          {results.length > 0 && (
            <div className="mt-4 overflow-x-auto rounded-lg border border-zinc-200 bg-white">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead className="border-b border-zinc-200 bg-zinc-50 text-zinc-600">
                  <tr>
                    <th className="px-4 py-3 font-medium">Quiz</th>
                    <th className="px-4 py-3 font-medium">Date</th>
                    <th className="px-4 py-3 font-medium">Score</th>
                    <th className="px-4 py-3 font-medium">Percentage</th>
                    <th className="px-4 py-3 font-medium">Result</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((r) => (
                    <tr key={r.id} className="border-b border-zinc-100 last:border-0">
                      <td className="px-4 py-3 font-medium text-zinc-950">{r.quiz_title}</td>
                      <td className="px-4 py-3 text-zinc-600">{formatDate(r.submitted_at)}</td>
                      <td className="px-4 py-3 text-zinc-700">
                        {r.score} / {r.total_marks}
                      </td>
                      <td className="px-4 py-3 text-zinc-700">{r.percentage}%</td>
                      <td className="px-4 py-3">
                        <span
                          className={`rounded px-2 py-0.5 text-xs font-semibold ${
                            r.passed ? 'bg-lime-200 text-lime-900' : 'bg-red-100 text-red-700'
                          }`}
                        >
                          {r.passed ? 'Passed' : 'Failed'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}