import { useState } from "react";
import LoginPage from "./pages/loginpage";
import SignupPage from "./pages/SignupPage";

export default function App() {
  const [view, setView] = useState("login");

  if (view === "signup") {
    return <SignupPage onSwitchToLogin={() => setView("login")} />;
  }

  return (
    <LoginPage
      onSwitchToSignup={() => setView("signup")}
      onLoginSuccess={(data) => {
        console.log("Logged in:", data);
        // Next step: decode role from JWT and redirect to dashboard
      }}
    />
  );
}