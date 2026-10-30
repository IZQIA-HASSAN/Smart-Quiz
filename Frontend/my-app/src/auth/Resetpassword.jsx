import { useState } from "react";
import "./ResetPassword.css";

export default function Resetpassword() {
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const validate = () => {
    if (password.length < 8) return "Password must be at least 8 characters.";
    if (!/[A-Za-z]/.test(password) || !/\d/.test(password))
      return "Password must contain at least one letter and one number.";
    if (password !== confirm) return "Passwords do not match.";
    return "";
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const message = validate();
    if (message) {
      setError(message);
      return;
    }
    setError("");
    setLoading(true);

    try {
      // Replace with your real API call, e.g.:
      // const token = new URLSearchParams(window.location.search).get("token");
      // const res = await fetch("/api/reset-password", {
      //   method: "POST",
      //   headers: { "Content-Type": "application/json" },
      //   body: JSON.stringify({ token, password }),
      // });
      // if (!res.ok) throw new Error("Reset failed. The link may have expired.");
      await new Promise((resolve) => setTimeout(resolve, 800)); // simulated request
      setSuccess(true);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="rp-page">
        <div className="rp-card">
          <h1>Password updated</h1>
          <p className="rp-sub">
            Your password has been reset. You can now log in with your new
            password.
          </p>
          <a className="rp-button rp-link" href="/login">
            Go to login
          </a>
        </div>
      </div>
    );
  }

  return (
    <div className="rp-page">
      <form className="rp-card" onSubmit={handleSubmit} noValidate>
        <h1>Reset password</h1>
        <p className="rp-sub">Enter a new password for your account.</p>

        <label htmlFor="password">New password</label>
        <input
          id="password"
          type={show ? "text" : "password"}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="new-password"
          required
        />

        <label htmlFor="confirm">Confirm password</label>
        <input
          id="confirm"
          type={show ? "text" : "password"}
          value={confirm}
          onChange={(e) => setConfirm(e.target.value)}
          autoComplete="new-password"
          required
        />

        <label className="rp-check">
          <input
            type="checkbox"
            checked={show}
            onChange={(e) => setShow(e.target.checked)}
          />
          Show passwords
        </label>

        {error && (
          <p className="rp-error" role="alert">
            {error}
          </p>
        )}

        <button className="rp-button" type="submit" disabled={loading}>
          {loading ? "Updating..." : "Reset password"}
        </button>
      </form>
    </div>
  );
}