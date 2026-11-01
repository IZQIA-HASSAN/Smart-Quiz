import { useState } from 'react';

// Change these if your backend uses different names
const LOGIN_URL = 'http://127.0.0.1:8000/api/auth/login/';
const IDENTIFIER_FIELD = 'username'; // the field name your login API expects (e.g. 'username' or 'email')

export default function Login({ onSwitchToSignup }) {
  const [formData, setFormData] = useState({
    identifier: '',
    password: '',
    remember: false,
  });

  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
    if (serverError) setServerError('');
  };

  const validate = () => {
    const newErrors = {};
    if (!formData.identifier.trim()) {
      newErrors.identifier = 'Username or email is required';
    }
    if (!formData.password) {
      newErrors.password = 'Password is required';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setIsLoading(true);
    setServerError('');

    try {
      const response = await fetch(LOGIN_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          [IDENTIFIER_FIELD]: formData.identifier.trim(),
          password: formData.password,
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        setServerError(data.detail || 'Incorrect username or password.');
        return;
      }

      // Keep the tokens. "Remember me" keeps them after the browser is closed.
      const storage = formData.remember ? localStorage : sessionStorage;
      storage.setItem('access', data.access);
      storage.setItem('refresh', data.refresh);

      // Redirect after login. Change this to your dashboard route.
      window.location.href = '/';
    } catch (error) {
      console.error(error);
      setServerError('Could not reach the server. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const inputClass = (hasError) =>
    `w-full rounded-md border bg-white px-3.5 py-2.5 text-sm text-zinc-900 placeholder-zinc-400 transition focus:outline-none focus:ring-2 ${
      hasError
        ? 'border-red-500 focus:ring-red-200'
        : 'border-zinc-300 focus:border-lime-600 focus:ring-lime-200'
    }`;

  const labelClass = 'mb-1.5 block text-sm font-medium text-zinc-700';

  return (
    <div className="flex min-h-screen bg-lime-50 text-zinc-800">
      {/* Left panel (large screens only) */}
      <aside className="hidden w-5/12 flex-col justify-between bg-zinc-950 p-12 text-white lg:flex">
        <a href="/" className="font-serif text-2xl font-bold">
          Smart<span className="text-lime-400">Quiz</span>
        </a>

        <div>
          <h1 className="font-serif text-4xl font-bold leading-tight">
            Welcome back.
            <span className="block text-lime-400">Pick up where you left off.</span>
          </h1>
          <p className="mt-6 max-w-sm text-zinc-300">
            Log in to take your quizzes, check your results or manage your classes.
          </p>
        </div>

        <p className="text-sm text-zinc-500">© {new Date().getFullYear()} SmartQuiz</p>
      </aside>

      {/* Form panel */}
      <main className="flex flex-1 items-center justify-center px-4 py-10 sm:px-8">
        <div className="w-full max-w-md">
          <a href="/" className="mb-6 block font-serif text-2xl font-bold text-zinc-950 lg:hidden">
            Smart<span className="bg-lime-400 px-1">Quiz</span>
          </a>

          <div className="rounded-lg border border-zinc-200 bg-white p-6 shadow-sm sm:p-8">
            <h2 className="font-serif text-2xl font-bold text-zinc-950">Log in</h2>
            <p className="mt-1 text-sm text-zinc-600">Enter your details to continue.</p>

            {serverError && (
              <div
                role="alert"
                className="mt-5 rounded-md border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700"
              >
                {serverError}
              </div>
            )}

            <form onSubmit={handleSubmit} className="mt-6 space-y-5" noValidate>
              {/* Username or email */}
              <div>
                <label htmlFor="identifier" className={labelClass}>Username or email</label>
                <input
                  id="identifier"
                  type="text"
                  name="identifier"
                  autoComplete="username"
                  value={formData.identifier}
                  onChange={handleChange}
                  placeholder="Enter your username or email"
                  className={inputClass(errors.identifier)}
                />
                {errors.identifier && <p className="mt-1 text-xs text-red-600">{errors.identifier}</p>}
              </div>

              {/* Password */}
              <div>
                <div className="mb-1.5 flex items-center justify-between">
                  <label htmlFor="password" className="text-sm font-medium text-zinc-700">Password</label>
                  <a href="/forgot-password" className="text-sm font-medium text-zinc-950 underline">
                    Forgot password?
                  </a>
                </div>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    name="password"
                    autoComplete="current-password"
                    value={formData.password}
                    onChange={handleChange}
                    className={`${inputClass(errors.password)} pr-16`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-xs font-semibold text-zinc-500 hover:text-zinc-900"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? 'Hide' : 'Show'}
                  </button>
                </div>
                {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password}</p>}
              </div>

              {/* Remember me */}
              <label className="flex cursor-pointer items-center gap-2.5">
                <input
                  type="checkbox"
                  name="remember"
                  checked={formData.remember}
                  onChange={handleChange}
                  className="h-4 w-4 accent-lime-600"
                />
                <span className="text-sm text-zinc-600">Keep me logged in</span>
              </label>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full rounded-md bg-lime-400 px-4 py-3 font-semibold text-zinc-950 transition hover:bg-lime-300 focus:outline-none focus:ring-2 focus:ring-zinc-950 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isLoading ? 'Logging in...' : 'Log in'}
              </button>
            </form>
          </div>

          <p className="mt-6 text-center text-sm text-zinc-600">
            Don't have an account?{' '}
            {onSwitchToSignup ? (
              <button type="button" onClick={onSwitchToSignup} className="font-semibold text-zinc-950 underline">
                Sign up
              </button>
            ) : (
              <a href="/signup" className="font-semibold text-zinc-950 underline">
                Sign up
              </a>
            )}
          </p>
        </div>
      </main>
    </div>
  );
}