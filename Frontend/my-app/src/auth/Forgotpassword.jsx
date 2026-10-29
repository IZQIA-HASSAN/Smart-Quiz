import { useState } from "react";
import "./ForgotPassword.css";

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function Forgotpassword({ onBackToLogin }) {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [status, setStatus] = useState("idle"); // idle | loading | sent

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!email.trim()) {
      setError("Please enter your email address.");
      return;
    }
    if (!EMAIL_REGEX.test(email)) {
      setError("Please enter a valid email address.");
      return;
    }

    setStatus("loading");
    try {
      // TODO: replace with your real API endpoint
      const res = await fetch("/api/auth/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });

      if (!res.ok) throw new Error("Request failed");
      setStatus("sent");
    } catch (err) {
      setError("Something went wrong. Please try again.");
      setStatus("idle");
    }
  };

  return (
    <div className="fp-wrapper">
      <div className="fp-card">
        {status === "sent" ? (
          <div className="fp-success">
            <div className="fp-icon">✉️</div>
            <h1>Check your email</h1>
            <p>
              If an account exists for <strong>{email}</strong>, we've sent a
              link to reset your password.
            </p>
            <button
              type="button"
              className="fp-button"
              onClick={() => {
                setStatus("idle");
                setEmail("");
              }}
            >
              Send again
            </button>
            <button type="button" className="fp-link" onClick={onBackToLogin}>
              ← Back to login
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} noValidate>
            <div className="fp-icon">🔒</div>
            <h1>Forgot password?</h1>
            <p className="fp-subtitle">
              Enter the email linked to your account and we'll send you a reset
              link.
            </p>

            <label htmlFor="email">Email address</label>
            <input
              id="email"
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={error ? "fp-input fp-input-error" : "fp-input"}
              autoComplete="email"
              autoFocus
              disabled={status === "loading"}
            />
            {error && (
              <p className="fp-error" role="alert">
                {error}
              </p>
            )}

            <button
              type="submit"
              className="fp-button"
              disabled={status === "loading"}
            >
              {status === "loading" ? "Sending..." : "Send reset link"}
            </button>

            <button type="button" className="fp-link" onClick={onBackToLogin}>
              ← Back to login
            </button>
          </form>
        )}
      </div>
    </div>
  );
}