import { useMemo, useState } from 'react';

const MOCK_QUIZZES = [
  { id: 1, title: 'Algebra Basics', questions: 15, duration: 20, attempts: 24, avgScore: 78, status: 'active' },
  { id: 2, title: 'World History: WW2', questions: 25, duration: 40, attempts: 18, avgScore: 64, status: 'active' },
  { id: 3, title: 'Intro to Python', questions: 20, duration: 30, attempts: 31, avgScore: 85, status: 'closed' },
  { id: 4, title: 'Cell Biology', questions: 12, duration: 15, attempts: 0, avgScore: null, status: 'draft' },
];

const MOCK_SUBMISSIONS = [
  { id: 1, student: 'Ayesha Khan', quiz: 'Algebra Basics', score: 87, submittedAt: '2 hours ago' },
  { id: 2, student: 'Bilal Ahmed', quiz: 'Intro to Python', score: 92, submittedAt: '5 hours ago' },
  { id: 3, student: 'Sara Malik', quiz: 'World History: WW2', score: 58, submittedAt: 'Yesterday' },
  { id: 4, student: 'Hamza Ali', quiz: 'Algebra Basics', score: 71, submittedAt: 'Yesterday' },
];

const statusStyles = {
  active: 'bg-lime-100 text-lime-800',
  closed: 'bg-zinc-200 text-zinc-700',
  draft: 'bg-amber-100 text-amber-800',
};

function scoreColor(score) {
  if (score >= 80) return 'text-lime-700';
  if (score >= 60) return 'text-zinc-900';
  return 'text-red-600';
}

export default function TeacherDashboard({ user, onLogout, onCreateQuiz }) {
  const [quizzes] = useState(MOCK_QUIZZES);
  const [submissions] = useState(MOCK_SUBMISSIONS);

  const stats = useMemo(() => {
    const scored = quizzes.filter((q) => q.avgScore !== null && q.attempts > 0);
    const totalAttempts = quizzes.reduce((sum, q) => sum + q.attempts, 0);
    const weighted = scored.reduce((sum, q) => sum + q.avgScore * q.attempts, 0);
    return {
      totalQuizzes: quizzes.length,
      activeQuizzes: quizzes.filter((q) => q.status === 'active').length,
      totalAttempts,
      avgScore: totalAttempts ? Math.round(weighted / totalAttempts) : null,
    };
  }, [quizzes]);

  const statCards = [
    { label: 'Total quizzes', value: stats.totalQuizzes },
    { label: 'Active quizzes', value: stats.activeQuizzes },
    { label: 'Total attempts', value: stats.totalAttempts },
    { label: 'Average score', value: stats.avgScore !== null ? `${stats.avgScore}%` : '-' },
  ];

  const displayName = user?.full_name || user?.first_name || user?.email || 'Teacher';

  return (
    <div className="min-h-screen bg-lime-50 text-zinc-800">
      {/* Top bar */}
      <header className="border-b border-zinc-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-8">
          <a href="/" className="font-serif text-2xl font-bold text-zinc-950">
            Smart<span className="bg-lime-400 px-1">Quiz</span>
          </a>
          <div className="flex items-center gap-4">
            <span className="hidden text-sm text-zinc-600 sm:inline">{displayName}</span>
            <button
              type="button"
              onClick={onLogout}
              className="rounded-md border border-zinc-300 px-3.5 py-2 text-sm font-medium text-zinc-700 transition hover:border-zinc-500 hover:text-zinc-950"
            >
              Log out
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-8">
        {/* Heading + primary action */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="font-serif text-3xl font-bold text-zinc-950">Welcome back, {displayName}</h1>
            <p className="mt-1 text-sm text-zinc-600">Here's how your quizzes are doing.</p>
          </div>
          <button
            type="button"
            onClick={onCreateQuiz}
            className="rounded-md bg-lime-400 px-5 py-3 font-semibold text-zinc-950 transition hover:bg-lime-300 focus:outline-none focus:ring-2 focus:ring-zinc-950 focus:ring-offset-2"
          >
            + Create quiz
          </button>
        </div>

        {/* Stats */}
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {statCards.map((card) => (
            <div key={card.label} className="rounded-lg border border-zinc-200 bg-white p-5 shadow-sm">
              <p className="text-xs font-medium uppercase tracking-wide text-zinc-500">{card.label}</p>
              <p className="mt-2 font-serif text-3xl font-bold text-zinc-950">{card.value}</p>
            </div>
          ))}
        </section>

        {/* Quizzes table */}
        <section className="rounded-lg border border-zinc-200 bg-white shadow-sm">
          <div className="border-b border-zinc-200 px-5 py-4">
            <h2 className="font-serif text-xl font-bold text-zinc-950">Your quizzes</h2>
          </div>

          {quizzes.length === 0 ? (
            <div className="px-5 py-12 text-center">
              <p className="text-sm text-zinc-600">You haven't created any quizzes yet.</p>
              <button
                type="button"
                onClick={onCreateQuiz}
                className="mt-4 rounded-md bg-lime-400 px-4 py-2.5 text-sm font-semibold text-zinc-950 hover:bg-lime-300"
              >
                Create your first quiz
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[640px] text-left text-sm">
                <thead className="bg-zinc-50 text-xs uppercase tracking-wide text-zinc-500">
                  <tr>
                    <th className="px-5 py-3 font-medium">Title</th>
                    <th className="px-5 py-3 font-medium">Questions</th>
                    <th className="px-5 py-3 font-medium">Time</th>
                    <th className="px-5 py-3 font-medium">Attempts</th>
                    <th className="px-5 py-3 font-medium">Avg score</th>
                    <th className="px-5 py-3 font-medium">Status</th>
                    <th className="px-5 py-3 font-medium"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-100">
                  {quizzes.map((quiz) => (
                    <tr key={quiz.id} className="hover:bg-lime-50/50">
                      <td className="px-5 py-3.5 font-medium text-zinc-950">{quiz.title}</td>
                      <td className="px-5 py-3.5 text-zinc-600">{quiz.questions}</td>
                      <td className="px-5 py-3.5 text-zinc-600">{quiz.duration} min</td>
                      <td className="px-5 py-3.5 text-zinc-600">{quiz.attempts}</td>
                      <td className="px-5 py-3.5 text-zinc-600">
                        {quiz.avgScore !== null ? `${quiz.avgScore}%` : '-'}
                      </td>
                      <td className="px-5 py-3.5">
                        <span
                          className={`rounded-full px-2.5 py-1 text-xs font-medium capitalize ${statusStyles[quiz.status]}`}
                        >
                          {quiz.status}
                        </span>
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <button
                          type="button"
                          className="text-sm font-semibold text-zinc-950 underline hover:text-lime-700"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Recent submissions */}
        <section className="rounded-lg border border-zinc-200 bg-white shadow-sm">
          <div className="border-b border-zinc-200 px-5 py-4">
            <h2 className="font-serif text-xl font-bold text-zinc-950">Recent submissions</h2>
          </div>
          {submissions.length === 0 ? (
            <p className="px-5 py-10 text-center text-sm text-zinc-600">No submissions yet.</p>
          ) : (
            <ul className="divide-y divide-zinc-100">
              {submissions.map((s) => (
                <li key={s.id} className="flex items-center justify-between gap-4 px-5 py-3.5">
                  <div className="min-w-0">
                    <p className="truncate font-medium text-zinc-950">{s.student}</p>
                    <p className="truncate text-sm text-zinc-500">
                      {s.quiz} · {s.submittedAt}
                    </p>
                  </div>
                  <span className={`font-serif text-xl font-bold ${scoreColor(s.score)}`}>{s.score}%</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  );
}