import { useState } from 'react';

export default function Signup({ onSwitchToLogin }) {
  const [formData, setFormData] = useState({
    fullName: '',
    email: '',
    role: 'student',
    password: '',
    confirmPassword: '',
    agreeToTerms: false,
  });

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [errors, setErrors] = useState({});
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
  };

  const passwordCriteria = [
    { label: 'At least 8 characters', valid: formData.password.length >= 8 },
    { label: 'A number', valid: /\d/.test(formData.password) },
    { label: 'A special character', valid: /[!@#$%^&*(),.?":{}|<>]/.test(formData.password) },
    { label: 'Upper and lower case letters', valid: /[a-z]/.test(formData.password) && /[A-Z]/.test(formData.password) },
  ];

  const isPasswordValid = passwordCriteria.every((c) => c.valid);

  const validate = () => {
    const newErrors = {};

    if (!formData.fullName.trim()) {
      newErrors.fullName = 'Full name is required';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email address is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (!isPasswordValid) {
      newErrors.password = 'Password does not meet all the requirements';
    }

    if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match';
    }

    if (!formData.agreeToTerms) {
      newErrors.agreeToTerms = 'You must accept the terms to continue';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setIsLoading(true);
    try {
      // Simulated API call. Replace with the real signup request.
      await new Promise((resolve) => setTimeout(resolve, 1500));
      alert('Account created successfully!');
    } catch (error) {
      console.error(error);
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

  const toggleClass =
    'absolute right-3 top-1/2 -translate-y-1/2 text-xs font-semibold text-zinc-500 hover:text-zinc-900';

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
            Create timed quizzes.
            <span className="block text-lime-400">Get fair results.</span>
          </h1>
          <ul className="mt-8 space-y-3 text-zinc-300">
            <li className="border-l-2 border-lime-400 pl-3">Timer is enforced by the server</li>
            <li className="border-l-2 border-lime-400 pl-3">Quizzes are marked automatically</li>
            <li className="border-l-2 border-lime-400 pl-3">Teachers see every student's result</li>
          </ul>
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
            <h2 className="font-serif text-2xl font-bold text-zinc-950">Create your account</h2>
            <p className="mt-1 text-sm text-zinc-600">It only takes a minute.</p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-5" noValidate>
              {/* Role */}
              <div>
                <span className={labelClass}>I am a</span>
                <div className="grid grid-cols-2 gap-2">
                  {['student', 'teacher'].map((r) => (
                    <label
                      key={r}
                      className={`cursor-pointer rounded-md border px-3 py-2.5 text-center text-sm font-medium capitalize transition ${
                        formData.role === r
                          ? 'border-zinc-950 bg-zinc-950 text-lime-300'
                          : 'border-zinc-300 text-zinc-700 hover:border-zinc-500'
                      }`}
                    >
                      <input
                        type="radio"
                        name="role"
                        value={r}
                        checked={formData.role === r}
                        onChange={handleChange}
                        className="sr-only"
                      />
                      {r}
                    </label>
                  ))}
                </div>
              </div>

              {/* Full name */}
              <div>
                <label htmlFor="fullName" className={labelClass}>Full name</label>
                <input
                  id="fullName"
                  type="text"
                  name="fullName"
                  autoComplete="name"
                  value={formData.fullName}
                  onChange={handleChange}
                  placeholder="John Doe"
                  className={inputClass(errors.fullName)}
                />
                {errors.fullName && <p className="mt-1 text-xs text-red-600">{errors.fullName}</p>}
              </div>

              {/* Email */}
              <div>
                <label htmlFor="email" className={labelClass}>Email address</label>
                <input
                  id="email"
                  type="email"
                  name="email"
                  autoComplete="email"
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="you@example.com"
                  className={inputClass(errors.email)}
                />
                {errors.email && <p className="mt-1 text-xs text-red-600">{errors.email}</p>}
              </div>

              {/* Password */}
              <div>
                <label htmlFor="password" className={labelClass}>Password</label>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    name="password"
                    autoComplete="new-password"
                    value={formData.password}
                    onChange={handleChange}
                    className={`${inputClass(errors.password)} pr-16`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className={toggleClass}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? 'Hide' : 'Show'}
                  </button>
                </div>
                {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password}</p>}

                {formData.password && (
                  <ul className="mt-3 grid grid-cols-2 gap-x-3 gap-y-1 text-xs">
                    {passwordCriteria.map((item) => (
                      <li key={item.label} className={item.valid ? 'text-lime-700' : 'text-zinc-500'}>
                        {item.valid ? '✓' : '○'} {item.label}
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              {/* Confirm password */}
              <div>
                <label htmlFor="confirmPassword" className={labelClass}>Confirm password</label>
                <div className="relative">
                  <input
                    id="confirmPassword"
                    type={showConfirmPassword ? 'text' : 'password'}
                    name="confirmPassword"
                    autoComplete="new-password"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    className={`${inputClass(errors.confirmPassword)} pr-16`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className={toggleClass}
                    aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
                  >
                    {showConfirmPassword ? 'Hide' : 'Show'}
                  </button>
                </div>
                {errors.confirmPassword && (
                  <p className="mt-1 text-xs text-red-600">{errors.confirmPassword}</p>
                )}
              </div>

              {/* Terms */}
              <div>
                <label className="flex cursor-pointer items-start gap-2.5">
                  <input
                    type="checkbox"
                    name="agreeToTerms"
                    checked={formData.agreeToTerms}
                    onChange={handleChange}
                    className="mt-0.5 h-4 w-4 accent-lime-600"
                  />
                  <span className="text-sm text-zinc-600">
                    I agree to the{' '}
                    <a href="/terms" className="font-medium text-zinc-950 underline">Terms of Service</a> and{' '}
                    <a href="/privacy" className="font-medium text-zinc-950 underline">Privacy Policy</a>.
                  </span>
                </label>
                {errors.agreeToTerms && (
                  <p className="mt-1 text-xs text-red-600">{errors.agreeToTerms}</p>
                )}
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full rounded-md bg-lime-400 px-4 py-3 font-semibold text-zinc-950 transition hover:bg-lime-300 focus:outline-none focus:ring-2 focus:ring-zinc-950 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isLoading ? 'Creating account...' : 'Create account'}
              </button>
            </form>
          </div>

          <p className="mt-6 text-center text-sm text-zinc-600">
            Already have an account?{' '}
            <button
              type="button"
              onClick={onSwitchToLogin}
              className="font-semibold text-zinc-950 underline"
            >
              Sign in
            </button>
          </p>
        </div>
      </main>
    </div>
  );
}