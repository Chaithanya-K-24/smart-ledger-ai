import { useNavigate } from "react-router-dom";
import "../styles/landing.css";

function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="lp-root">

      {/* ── NAV ── */}
      <nav className="lp-nav">
        <div className="lp-nav-brand">
          <span className="lp-nav-icon">⬡</span>
          Smart Ledger AI
        </div>
        <div className="lp-nav-links">
          <a href="#features">Features</a>
          <a href="#tech">Tech stack</a>
          <a href="#about">About</a>
          <button className="lp-nav-cta" onClick={() => navigate("/login")}>
            Get started
          </button>
        </div>
      </nav>

      {/* ── HERO ── */}
      <section className="lp-hero">
        <div className="lp-badge">✦ AI-powered club management</div>
        <h1>
          Welcome to<br />
          <span className="lp-gradient-text">Smart Ledger AI</span>
        </h1>
        <p>
          The intelligent platform for managing members, tracking finances,
          and unlocking insights — all powered by AI.
        </p>
        <div className="lp-hero-btns">
          <button className="btn-primary" onClick={() => navigate("/login")}>
            ⟶ &nbsp;Get started
          </button>
        </div>
      </section>

      {/* ── STATS ── */}
      <div className="lp-stats">
        <div className="lp-stat">
          <span className="lp-stat-num">10+</span>
          <span className="lp-stat-label">Members managed</span>
        </div>
        <div className="lp-stat">
          <span className="lp-stat-num">60+</span>
          <span className="lp-stat-label">Transactions tracked</span>
        </div>
        <div className="lp-stat">
          <span className="lp-stat-num">99.9%</span>
          <span className="lp-stat-label">Uptime</span>
        </div>
      </div>

      {/* ── FEATURES ── */}
      <section className="lp-section" id="features">
        <div className="lp-section-label">What you get</div>
        <h2 className="lp-section-title">Everything your club needs</h2>
        <p className="lp-section-sub">
          From member onboarding to financial reporting — Smart Ledger AI
          handles it all, with an AI assistant that thinks ahead.
        </p>

        <div className="lp-features-grid">

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-purple">👥</div>
            <h3>Member management</h3>
            <p>
              Onboard, update, and track all club members in one place.
              View profiles, membership status, and activity history instantly.
            </p>
            <div className="lp-feat-tag">🗄 MongoDB CRUD</div>
          </div>

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-teal">💰</div>
            <h3>Transaction tracking</h3>
            <p>
              Log dues, payments, and expenses with full audit trails.
              Reconcile accounts and flag discrepancies automatically.
            </p>
            <div className="lp-feat-tag">🗄 MongoDB collections</div>
          </div>

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-blue">🤖</div>
            <h3>AI chatbot assistant</h3>
            <p>
              Ask questions in plain language — "show overdue members this
              month" — and get instant, accurate answers.
            </p>
            <div className="lp-feat-tag">✦ LLM-powered</div>
          </div>

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-amber">📊</div>
            <h3>Analytics dashboard</h3>
            <p>
              Revenue trends, membership growth, and churn risk — all
              visualized in real-time. Export reports with one click.
            </p>
            <div className="lp-feat-tag">📈 Smart analytics</div>
          </div>

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-green">📋</div>
            <h3>Member summary view</h3>
            <p>
              Compact summary cards for each member — quick stats, outstanding
              balance, and last interaction at a glance.
            </p>
            <div className="lp-feat-tag">👁 At-a-glance view</div>
          </div>

          <div className="lp-feat-card">
            <div className="lp-feat-icon ic-pink">🔒</div>
            <h3>Secure role-based access</h3>
            <p>
              Staff-level permissions, JWT authentication, and encrypted
              sessions ensure only the right people see the right data.
            </p>
            <div className="lp-feat-tag">🛡 JWT + token auth</div>
          </div>

        </div>
      </section>

      {/* ── TECH STACK ── */}
      <section className="lp-tech-section" id="tech">
        <div className="lp-section-label">Powered by</div>
        <h2 className="lp-section-title">Built on a modern stack</h2>
        <div className="lp-tech-row">
          {[
            "🍃 MongoDB",
            "🐍 Python / Flask",
            "⚛ React",
            "🤖 AI Chatbot",
            "📊 Analytics engine",
            "🔒 JWT Auth",
            "🔌 REST API",
          ].map((tech) => (
            <div className="lp-tech-pill" key={tech}>{tech}</div>
          ))}
        </div>
      </section>

      {/* ── BOTTOM CTA ── */}
      <section className="lp-cta-section" id="about">
        <div className="lp-cta-box">
          <h2>Ready to manage smarter?</h2>
          <p>
            Sign in to your Smart Ledger AI account and take control of your
            club's operations with the power of AI.
          </p>
          <button
            className="btn-primary btn-large"
            onClick={() => navigate("/login")}
          >
            ⟶ &nbsp;Sign in now
          </button>
        </div>
      </section>

      {/* ── FOOTER ── */}
      <footer className="lp-footer">
        <span>⬡ Smart Ledger AI</span>
        <span>Powered by AI. Built for clubs.</span>
      </footer>

    </div>
  );
}

export default LandingPage;
