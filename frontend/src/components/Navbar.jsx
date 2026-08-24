import { Link, useLocation, useNavigate } from "react-router-dom";
import "../styles/navbar.css";

function Navbar() {

  const navigate = useNavigate();
  const location = useLocation();

  const logout = () => {

    localStorage.removeItem("token");
    localStorage.removeItem("staff");

    navigate("/");

  };

  const isActive = (path) => location.pathname === path;

  return (

    <aside className="sidebar">

      <div className="sidebar-top">

        <div className="logo-circle">
          🤖
        </div>

        <div>

          <h2 className="sidebar-logo">
            Smart Ledger
          </h2>

          <p className="sidebar-subtitle">
            AI Assistant
          </p>

        </div>

      </div>

      <nav className="sidebar-menu">

        <Link
          to="/dashboard"
          className={`sidebar-link ${isActive("/dashboard") ? "active" : ""}`}
        >
          <span>📊</span>
          Dashboard
        </Link>

        <Link
          to="/members"
          className={`sidebar-link ${isActive("/members") ? "active" : ""}`}
        >
          <span>👥</span>
          Members
        </Link>

        <Link
          to="/clubs"
          className={`sidebar-link ${isActive("/clubs") ? "active" : ""}`}
        >
          <span>🏢</span>
          Clubs
        </Link>

        <Link
          to="/chat"
          className={`sidebar-link ${isActive("/chat") ? "active" : ""}`}
        >
          <span>🤖</span>
          AI Chat
        </Link>

        <Link
          to="/summary"
          className={`sidebar-link ${isActive("/summary") ? "active" : ""}`}
        >
          <span>📑</span>
          Member Summary
        </Link>

        <Link
          to="/statistics"
          className={`sidebar-link ${isActive("/statistics") ? "active" : ""}`}
        >
          <span>📈</span>
          Statistics
        </Link>

      </nav>

      <button
        className="logout-button"
        onClick={logout}
      >

        🚪 Logout

      </button>

    </aside>

  );

}

export default Navbar;