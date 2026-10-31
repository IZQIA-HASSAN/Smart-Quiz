import "./Home.css";

const features = [
  {
    icon: "⚡",
    title: "Fast by default",
    text: "Pages load instantly and stay responsive, even on slow connections.",
  },
  {
    icon: "🔒",
    title: "Secure accounts",
    text: "Your data is protected with modern authentication and easy password recovery.",
  },
  {
    icon: "📱",
    title: "Works everywhere",
    text: "A clean, responsive design that looks great on phones, tablets and desktops.",
  },
  {
    icon: "🤝",
    title: "Friendly support",
    text: "Real people ready to help whenever you get stuck.",
  },
];

const steps = [
  { title: "Create an account", text: "Sign up in under a minute with just your email." },
  { title: "Set up your space", text: "Customize everything to fit the way you work." },
  { title: "Start getting results", text: "Invite your team and see progress right away." },
];

export default function Home() {
  return (
    <div className="home">
      <header className="home-nav">
        <a className="home-logo" href="/">
          Brand<span>.</span>
        </a>
        <nav>
          <a href="#features">Features</a>
          <a href="#how">How it works</a>
          <a href="#contact">Contact</a>
        </nav>
        <div className="home-nav-actions">
          <a className="btn btn-ghost" href="/login">
            Log in
          </a>
          <a className="btn btn-primary" href="/signup">
            Get started
          </a>
        </div>
      </header>

      <section className="hero">
        <span className="hero-badge">New · Version 2.0 is here</span>
        <h1>
          Everything you need,
          <br />
          <span className="gradient-text">all in one place.</span>
        </h1>
        <p>
          A simple, secure and beautiful way to manage your work. Get set up in
          minutes and focus on what matters.
        </p>
        <div className="hero-actions">
          <a className="btn btn-primary btn-lg" href="/signup">
            Start for free
          </a>
          <a className="btn btn-outline btn-lg" href="#features">
            Learn more
          </a>
        </div>
      </section>

      <section id="features" className="section">
        <h2>Why people love it</h2>
        <p className="section-sub">Built to be simple, reliable and a pleasure to use.</p>
        <div className="feature-grid">
          {features.map((f) => (
            <div className="feature-card" key={f.title}>
              <div className="feature-icon">{f.icon}</div>
              <h3>{f.title}</h3>
              <p>{f.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="how" className="section section-alt">
        <h2>How it works</h2>
        <p className="section-sub">Three easy steps to get going.</p>
        <div className="steps">
          {steps.map((s, i) => (
            <div className="step" key={s.title}>
              <div className="step-number">{i + 1}</div>
              <h3>{s.title}</h3>
              <p>{s.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="contact" className="cta">
        <h2>Ready to get started?</h2>
        <p>Join thousands of happy users today. No credit card required.</p>
        <a className="btn btn-light btn-lg" href="/signup">
          Create your free account
        </a>
      </section>

      <footer className="home-footer">
        <p>© {new Date().getFullYear()} Brand. All rights reserved.</p>
        <div>
          <a href="/privacy">Privacy</a>
          <a href="/terms">Terms</a>
          <a href="/login">Log in</a>
        </div>
      </footer>
    </div>
  );
}