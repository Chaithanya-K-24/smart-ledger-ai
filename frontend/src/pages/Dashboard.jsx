import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import "../styles/Dashboard.css";

function Dashboard() {
  const navigate = useNavigate();

  const [stats, setStats] = useState({
    totalMembers: 0,
    totalTransactions: 0,
    totalClubs: 0,
  });

  const [showTransactionModal, setShowTransactionModal] = useState(false);

  const [showFeatureModal, setShowFeatureModal] = useState(false);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const token = localStorage.getItem("token");

      const response = await fetch(
        "http://127.0.0.1:8000/api/dashboard/stats",
        {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      setStats(data);
    } catch (error) {
      console.error("Error fetching dashboard stats:", error);
    }
  };

  return (
    <>
      <Navbar />

      <div className="dashboard-page">

        {/* Welcome Banner */}

        <div className="welcome-banner">

          <div>

            <span className="welcome-tag">
              ✨ AI Powered Dashboard
            </span>

            <h1>
              Welcome to Smart Ledger AI
            </h1>

            <p>
              Manage members, clubs and transactions with an
              intelligent workspace powered by AI and designed
              for seamless organization.
            </p>

          </div>

          <button
            className="primary-btn"
            onClick={() => navigate("/chat")}
          >
            Open AI Assistant
          </button>

        </div>

        {/* Feature Cards */}

        <div className="feature-grid">

          <div className="feature-card">

            <div className="feature-icon">
              👥
            </div>

            <h3>
              Members
            </h3>

            <h2>
              {stats.totalMembers}
            </h2>

            <p>
              Registered members in your organization.
            </p>

            <button
              onClick={() => navigate("/members")}
            >
              Manage Members
            </button>

          </div>

          <div className="feature-card">

            <div className="feature-icon">
              💳
            </div>

            <h3>
              Transactions
            </h3>

            <h2>
              {stats.totalTransactions}
            </h2>

            <p>
              Track and organize financial records securely.
            </p>

            <button
              onClick={() => setShowTransactionModal(true)}
            >
              View Transactions
            </button>

          </div>

          <div className="feature-card">

            <div className="feature-icon">
              🏢
            </div>

            <h3>
              Clubs
            </h3>

            <h2>
              {stats.totalClubs}
            </h2>

            <p>
              Manage clubs and member assignments efficiently.
            </p>

            <button
              onClick={() => navigate("/clubs")}
            >
              View Clubs
            </button>

          </div>

        </div>

        {/* Bottom Grid */}

        <div className="bottom-grid">

          {/* AI Assistant */}

          <div className="ai-card">

            <h2>
              🤖 Smart Ledger AI Assistant
            </h2>

            <p>
              Ask questions, generate summaries and simplify
              your daily management tasks using AI.
            </p>

            <div className="ai-examples">

              <div>
                Show Active Members
              </div>

              <div>
                Generate Summary
              </div>

              <div>
                Recent Transactions
              </div>

              <div>
                Club Information
              </div>

            </div>

            <button
              className="primary-btn"
              onClick={() => navigate("/chat")}
            >
              Start AI Chat
            </button>

          </div>

          {/* Quick Actions */}

          <div className="quick-card">

            <h2>
              ⚡ Quick Actions
            </h2>

            <div className="action-list">

              <button
                onClick={() => navigate("/members")}
              >
                Add Member
              </button>

              <button
                onClick={() => navigate("/clubs")}
              >
                Add Club
              </button>

              <button
                onClick={() => setShowTransactionModal(true)}
              >
                Add Transaction
              </button>

              <button
                onClick={() => navigate("/statistics")}
              >
                Generate Report
              </button>

            </div>

          </div>

        </div>
                {/* Recent Activity */}

        <div className="activity-card">

          <div className="activity-header">

            <h2>Recent Activity</h2>

            <span>Today</span>

          </div>

          <div className="activity-list">

            <div className="activity-item">

              <span>👥</span>

              <div>

                <h4>New Member Registered</h4>

                <p>
                  A new member has been successfully added to the organization.
                </p>

              </div>

            </div>

            <div className="activity-item">

              <span>🏢</span>

              <div>

                <h4>Club Updated</h4>

                <p>
                  Club information has been updated successfully.
                </p>

              </div>

            </div>

            <div className="activity-item">

              <span>🤖</span>

              <div>

                <h4>AI Summary Generated</h4>

                <p>
                  Smart Ledger AI prepared a summary for your latest data.
                </p>

              </div>

            </div>

            <div className="activity-item">

              <span>💳</span>

              <div>

                <h4>Transaction Processed</h4>

                <p>
                  Financial records have been synchronized successfully.
                </p>

              </div>

            </div>

          </div>

        </div>

        {/* Footer */}

        <div className="dashboard-footer">

          <div>

            <h3>Smart Ledger AI</h3>

            <p>

              Intelligent member management, club organization and
              transaction tracking in one unified platform.

            </p>

          </div>

          <button
            className="primary-btn"
            onClick={() => setShowFeatureModal(true)}
          >
            Explore Features
          </button>

        </div>

        {/* Explore Features Modal */}

        {showFeatureModal && (

          <div className="feature-modal-overlay">

            <div className="feature-modal">

              <div className="feature-header">

                <h2>✨ Smart Ledger AI</h2>

                <button
                  className="close-feature-btn"
                  onClick={() => setShowFeatureModal(false)}
                >
                  ✕
                </button>

              </div>

              <p>

                Welcome to Smart Ledger AI. Manage members,
                clubs and transactions from one intelligent
                dashboard powered by AI.

              </p>

              <div className="feature-list">

                <div className="feature-box">
                  👥 Manage Members
                </div>

                <div className="feature-box">
                  🏢 Manage Clubs
                </div>

                <div className="feature-box">
                  💳 Track Transactions
                </div>

                <div className="feature-box">
                  🤖 AI Assistant
                </div>

                <div className="feature-box">
                  📊 Generate Reports
                </div>

                <div className="feature-box">
                  🔒 Secure Data
                </div>

              </div>

              <button
                className="feature-start-btn"
                onClick={() => setShowFeatureModal(false)}
              >
                Start Exploring
              </button>

            </div>

          </div>

        )}

        {/* Transaction Modal */}

        {showTransactionModal && (

          <div className="modal-overlay">

            <div className="transaction-modal">

              <h2>💳 Transaction Center</h2>

              <p>

                Total Transactions :
                <strong> {stats.totalTransactions}</strong>

              </p>

              <div className="modal-buttons">

                <button
                  onClick={() =>
                    alert("New transaction recorded successfully!")
                  }
                >
                  Record Transaction
                </button>

                <button
                  onClick={() =>
                    alert(
                      `Total Transactions : ${stats.totalTransactions}`
                    )
                  }
                >
                  View Summary
                </button>

                <button
                  onClick={() =>
                    alert("Transaction report exported successfully.")
                  }
                >
                  Export Report
                </button>

                <button
                  className="close-btn"
                  onClick={() => setShowTransactionModal(false)}
                >
                  Close
                </button>

              </div>

            </div>

          </div>

        )}

      </div>

    </>

  );

}

export default Dashboard;