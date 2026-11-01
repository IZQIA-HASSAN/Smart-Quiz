import { useState } from "react";
import Signup from "../auth/Signup";
import Login from "../auth/Login";

const features = [
  {
    icon: "⏱️",
    title: "Server-timed exams",
    text: "The clock starts when the student starts and is enforced by the server, so refreshing or editing the page can't buy extra time.",
  },
  {
    icon: "✅",
    title: "Instant grading",
    text: "Answers are marked automatically the moment a quiz is submitted. Scores, percentages and pass/fail appear immediately.",
  },
  {
    icon: "🔒",
    title: "Answers stay hidden",
    text: "Students only ever receive the questions and options. Correct answers never leave the server until grading.",
  },
  {
    icon: "📝",
    title: "Easy quiz builder",
    text: "Teachers add questions with multiple choices in one step, set marks and the time limit, then publish when ready.",
  },
  {
    icon: "📊",
    title: "Results at a glance",
    text: "Every student's score for a quiz in one list for teachers, and a full history for each student.",
  },
  {
    icon: "🎓",
    title: "Built for campus",
    text: "Separate teacher and student accounts, each seeing only what belongs to them.",
  },
];

const teacherSteps = [
  { title: "Create a quiz", text: "Add a title, subject, marks, pass percentage and a time limit." },
  { title: "Add questions", text: "Write questions with choices and mark the correct one." },
  { title: "Publish and review", text: "Open it to students, then view every result." },
];

const studentSteps = [
  { title: "Log in", text: "Sign in with your student account." },
  { title: "Start the quiz", text: "Your timer begins and the questions appear." },
  { title: "Submit and see your score", text: "Get your graded result straight away." },
];

const stats = [
  { value: "100%", label: "Auto-graded" },
  { value: "1", label: "Fair attempt per quiz" },
  { value: "24/7", label: "Access to results" },
];

function Steps({ items, accent }) {
  return (
    <ol className="mt-6 space-y-5">
      {items.map((s, i) => (
        <li key={s.title} className="flex gap-4">
          <span
            className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full font-serif text-lg font-bold ${accent}`}
          >
            {i + 1}
          </span>
          <div>
            <h4 className="font-semibold text-zinc-950">{s.title}</h4>
            <p className="text-sm text-slate-600">{s.text}</p>
          </div>
        </li>
      ))}
    </ol>
  );
}

export default function Home() {
  const [open, setOpen] = useState(false);

  const links = [
    { href: "#features", label: "Features" },
    { href: "#how", label: "How it works" },
    { href: "#contact", label: "Contact" },
  ];

  return (
    <div className="min-h-screen bg-lime-50 font-sans text-slate-800">
      {/* Top strip */}
      <div className="bg-zinc-950 px-4 py-2 text-center text-xs tracking-wide text-lime-300">
        Online examinations for modern campuses
      </div>

      {/* Navigation */}
      <header className="sticky top-0 z-30 border-b border-stone-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <a href="/" className="flex items-center gap-2">
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-zinc-950 text-xl text-lime-400">
              🎓
            </span>
            <span className="font-serif text-xl font-bold text-zinc-950">
              Smart<span className="text-lime-600">Quiz</span>
            </span>
          </a>

          <nav className="hidden items-center gap-8 md:flex">
            {links.map((l) => (
              <a
                key={l.href}
                href={l.href}
                className="text-sm font-medium text-slate-600 transition hover:text-zinc-950"
              >
                {l.label}
              </a>
            ))}
          </nav>

          <div className="hidden items-center gap-3 md:flex">
            <a
              href="/Login"
              className="rounded-lg px-4 py-2 text-sm font-semibold text-zinc-950 transition hover:bg-stone-100"
            >
              Log in
            </a>
            <a
              href="/Signup"
              className="rounded-lg bg-zinc-950 px-4 py-2 text-sm font-semibold text-white shadow transition hover:bg-zinc-800"
            >
              Get started
            </a>
          </div>

          <button
            onClick={() => setOpen(!open)}
            className="rounded-lg p-2 text-zinc-950 hover:bg-stone-100 md:hidden"
            aria-label="Toggle menu"
          >
            <svg className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              {open ? (
                <path strokeLinecap="round" d="M6 6l12 12M18 6L6 18" />
              ) : (
                <path strokeLinecap="round" d="M4 7h16M4 12h16M4 17h16" />
              )}
            </svg>
          </button>
        </div>

        {open && (
          <div className="space-y-1 border-t border-stone-200 bg-white px-4 py-3 md:hidden">
            {links.map((l) => (
              <a
                key={l.href}
                href={l.href}
                onClick={() => setOpen(false)}
                className="block rounded-lg px-3 py-2 text-sm font-medium text-slate-700 hover:bg-stone-100"
              >
                {l.label}
              </a>
            ))}
            <div className="flex gap-3 pt-2">
              <a href="/login" className="flex-1 rounded-lg border border-zinc-950 px-4 py-2 text-center text-sm font-semibold text-zinc-950">
                Log in
              </a>
              <a href="/signup" className="flex-1 rounded-lg bg-zinc-950 px-4 py-2 text-center text-sm font-semibold text-white">
                Get started
              </a>
            </div>
          </div>
        )}
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden bg-zinc-950 text-white">
        <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-lime-400/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 -left-16 h-96 w-96 rounded-full bg-lime-300/10 blur-3xl" />

        <div className="relative mx-auto grid max-w-6xl items-center gap-12 px-4 py-20 md:grid-cols-2 md:py-28">
          <div>
            <span className="inline-block rounded-full border border-lime-400/40 bg-lime-400/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-lime-300">
              Exams made simple
            </span>
            <h1 className="mt-6 font-serif text-4xl font-bold leading-tight sm:text-5xl lg:text-6xl">
              Where every quiz
              <span className="block text-lime-400">earns its grade.</span>
            </h1>
            <p className="mt-6 max-w-lg text-lg leading-relaxed text-zinc-300">
              Create timed quizzes, let students take them securely, and get
              fair, instant results. Built for teachers and students on campus.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <a
                href="/signup"
                className="rounded-lg bg-lime-400 px-7 py-3 text-base font-bold text-zinc-950 shadow-lg transition hover:bg-lime-300"
              >
                Create your account
              </a>
              <a
                href="#features"
                className="rounded-lg border border-white/30 px-7 py-3 text-base font-semibold text-white transition hover:bg-white/10"
              >
                See how it works
              </a>
            </div>
          </div>

          {/* Quiz preview card */}
          <div className="relative mx-auto w-full max-w-md">
            <div className="rounded-2xl bg-white p-6 text-slate-800 shadow-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Geography · Question 2 of 10
                </span>
                <span className="rounded-full bg-red-50 px-3 py-1 font-mono text-sm font-bold text-red-600">
                  08:42
                </span>
              </div>
              <h3 className="mt-4 font-serif text-xl font-bold text-zinc-950">
                What is the capital of France?
              </h3>
              <div className="mt-4 space-y-3">
                {["London", "Paris", "Berlin"].map((c) => (
                  <div
                    key={c}
                    className={`rounded-lg border px-4 py-3 text-sm font-medium ${
                      c === "Paris"
                        ? "border-lime-400 bg-lime-50 text-zinc-950"
                        : "border-stone-200 text-slate-600"
                    }`}
                  >
                    {c}
                  </div>
                ))}
              </div>
              <div className="mt-5 h-2 overflow-hidden rounded-full bg-stone-200">
                <div className="h-full w-1/5 rounded-full bg-zinc-950" />
              </div>
            </div>
            <div className="absolute -bottom-4 -left-4 hidden rounded-xl bg-lime-400 px-4 py-2 text-sm font-bold text-zinc-950 shadow-lg sm:block">
              ✔ Score: 100%
            </div>
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="border-b border-stone-200 bg-white">
        <div className="mx-auto grid max-w-6xl grid-cols-1 divide-y divide-stone-200 px-4 sm:grid-cols-3 sm:divide-x sm:divide-y-0">
          {stats.map((s) => (
            <div key={s.label} className="py-8 text-center">
              <div className="font-serif text-4xl font-bold text-zinc-950">{s.value}</div>
              <div className="mt-1 text-sm uppercase tracking-wider text-slate-500">{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-6xl px-4 py-20">
        <div className="mx-auto max-w-2xl text-center">
          <span className="text-sm font-semibold uppercase tracking-widest text-lime-700">
            Features
          </span>
          <h2 className="mt-3 font-serif text-3xl font-bold text-zinc-950 sm:text-4xl">
            Everything a fair exam needs
          </h2>
          <p className="mt-4 text-slate-600">
            Simple for teachers to run, simple for students to take, and hard to cheat.
          </p>
        </div>

        <div className="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <div
              key={f.title}
              className="group rounded-xl border border-stone-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:border-lime-400 hover:shadow-lg"
            >
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-zinc-950 text-2xl">
                {f.icon}
              </div>
              <h3 className="mt-4 font-serif text-lg font-bold text-zinc-950">{f.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">{f.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="bg-white py-20">
        <div className="mx-auto max-w-6xl px-4">
          <div className="mx-auto max-w-2xl text-center">
            <span className="text-sm font-semibold uppercase tracking-widest text-lime-700">
              How it works
            </span>
            <h2 className="mt-3 font-serif text-3xl font-bold text-zinc-950 sm:text-4xl">
              One platform, two roles
            </h2>
          </div>

          <div className="mt-14 grid gap-8 md:grid-cols-2">
            <div className="rounded-2xl border border-stone-200 bg-stone-50 p-8">
              <span className="rounded-full bg-zinc-950 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-lime-300">
                For teachers
              </span>
              <h3 className="mt-4 font-serif text-2xl font-bold text-zinc-950">Run your exams</h3>
              <Steps items={teacherSteps} accent="bg-zinc-950 text-lime-300" />
            </div>

            <div className="rounded-2xl border border-stone-200 bg-stone-50 p-8">
              <span className="rounded-full bg-lime-400 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-zinc-950">
                For students
              </span>
              <h3 className="mt-4 font-serif text-2xl font-bold text-zinc-950">Take your quizzes</h3>
              <Steps items={studentSteps} accent="bg-lime-400 text-zinc-950" />
            </div>
          </div>
        </div>
      </section>

      {/* Call to action */}
      <section id="contact" className="px-4 py-20">
        <div className="relative mx-auto max-w-4xl overflow-hidden rounded-3xl bg-zinc-950 px-6 py-14 text-center text-white shadow-xl">
          <div className="pointer-events-none absolute -right-10 -top-10 h-48 w-48 rounded-full bg-lime-400/20 blur-2xl" />
          <h2 className="relative font-serif text-3xl font-bold sm:text-4xl">
            Ready for your next exam?
          </h2>
          <p className="relative mx-auto mt-4 max-w-xl text-zinc-300">
            Create an account as a teacher or a student and get started in minutes.
          </p>
          <div className="relative mt-8 flex flex-wrap justify-center gap-4">
            <a
              href="/signup"
              className="rounded-lg bg-lime-400 px-7 py-3 font-bold text-zinc-950 transition hover:bg-lime-300"
            >
              Sign up free
            </a>
            <a
              href="/login"
              className="rounded-lg border border-white/30 px-7 py-3 font-semibold text-white transition hover:bg-white/10"
            >
              Log in
            </a>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-stone-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 py-8 text-sm text-slate-500 sm:flex-row">
          <p>© {new Date().getFullYear()} SmartQuiz. All rights reserved.</p>
          <div className="flex gap-6">
            <a href="/privacy" className="hover:text-zinc-950">Privacy</a>
            <a href="/terms" className="hover:text-zinc-950">Terms</a>
            <a href="/login" className="hover:text-zinc-950">Log in</a>
          </div>
        </div>
      </footer>
    </div>
  );
}