import { useState } from "react";
import { signupInstitute, signupStudent } from "../api/auth";

export default function SignupPage({ onSwitchToLogin }) {
  const [mode, setMode] = useState("student"); // "student" | "institute"
  const [form, setForm] = useState({
    institute_name: "",
    full_name: "",
    email: "",
    password: "",
    join_code: "",
  });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);
    try {
      if (mode === "student") {
        await signupStudent({
          full_name: form.full_name,
          email: form.email,
          password: form.password,
          join_code: form.join_code,
        });
        setSuccess("Student account created. You can now sign in.");
      } else {
        await signupInstitute({
          institute_name: form.institute_name,
          full_name: form.full_name,
          email: form.email,
          password: form.password,
        });
        setSuccess("Institute registered. You can now sign in as admin.");
      }
      setForm({
        institute_name: "",
        full_name: "",
        email: "",
        password: "",
        join_code: "",
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-sm border border-slate-200 p-8">
        <h1 className="text-2xl font-bold text-slate-900">Create your account</h1>
        <p className="text-sm text-slate-500 mt-1">
          Join as a student or register a new institute.
        </p>

        {/* Mode toggle */}
        <div className="mt-5 grid grid-cols-2 rounded-lg bg-slate-100 p-1 text-sm font-medium">
          <button
            type="button"
            onClick={() => {
              setMode("student");
              setError("");
              setSuccess("");
            }}
            className={`rounded-md py-1.5 transition ${
              mode === "student"
                ? "bg-white text-slate-900 shadow-sm"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Student
          </button>
          <button
            type="button"
            onClick={() => {
              setMode("institute");
              setError("");
              setSuccess("");
            }}
            className={`rounded-md py-1.5 transition ${
              mode === "institute"
                ? "bg-white text-slate-900 shadow-sm"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Institute
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}
        {success && (
          <div className="mt-4 rounded-lg bg-emerald-50 border border-emerald-200 px-3 py-2 text-sm text-emerald-700">
            {success}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {mode === "institute" && (
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Institute Name
              </label>
              <input
                type="text"
                required
                value={form.institute_name}
                onChange={(e) =>
                  setForm({ ...form, institute_name: e.target.value })
                }
                placeholder="FAST NUCES"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Full Name
            </label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder={mode === "student" ? "Student One" : "Admin User"}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Email
            </label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="you@institute.edu.pk"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Password
            </label>
            <input
              type="password"
              required
              minLength={8}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="StrongPassword123!"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          {mode === "student" && (
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Semester Join Code
              </label>
              <input
                type="text"
                required
                value={form.join_code}
                onChange={(e) =>
                  setForm({ ...form, join_code: e.target.value })
                }
                placeholder="Paste semester join code"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm uppercase tracking-wide focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-indigo-600 text-white py-2.5 text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 transition"
          >
            {loading
              ? "Creating account..."
              : mode === "student"
              ? "Sign up as Student"
              : "Register Institute"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600">
          Already have an account?{" "}
          <button
            type="button"
            onClick={onSwitchToLogin}
            className="font-medium text-indigo-600 hover:underline"
          >
            Sign in
          </button>
        </p>
      </div>
    </div>
  );
}