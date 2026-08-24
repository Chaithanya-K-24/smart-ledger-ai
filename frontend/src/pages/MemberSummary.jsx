import { useState } from "react";
import Navbar from "../components/Navbar";
import API from "../services/api";
import Swal from "sweetalert2";
import "../styles/summary.css";

function MemberSummary() {

  const [memberId, setMemberId] = useState("");
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);

  const getSummary = async () => {

    if (!memberId.trim()) {

      Swal.fire({
        icon: "warning",
        title: "Member ID Required",
        text: "Please enter a valid Member ID.",
        confirmButtonColor: "#6d3df5"
      });

      return;
    }

    try {

      setLoading(true);
      setSummary(null); // IMPORTANT: reset old data

      const res = await API.post(
        "/api/ai/transaction-summary",
        {
          clubId: "club_001",
          memberId: memberId
        }
      );

      // SAFE SET
      setSummary(res.data || null);

    } catch (error) {

      console.log(error);

      Swal.fire({
        icon: "error",
        title: "Summary Not Found",
        text: "Unable to generate member summary.",
        confirmButtonColor: "#6d3df5"
      });

      setSummary(null);

    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Navbar />

      <div className="summary-page">

        {/* Hero */}
        <div className="summary-hero">

          <span className="hero-badge">
            ✨ Smart Ledger AI
          </span>

          <h1>
            Member Payment Summary
          </h1>

          <p>
            Generate AI-powered payment insights and member
            transaction summaries instantly from your Smart Ledger database.
          </p>

        </div>

        {/* Search Card */}
        <div className="search-card">

          <div className="search-left">

            <h3>
              Search Member
            </h3>

            <p>
              Enter a Member ID to generate an AI payment summary.
            </p>

          </div>

          <div className="search-right">

            <input
              type="text"
              placeholder="Enter Member ID (mem_001)"
              value={memberId}
              onChange={(e) => setMemberId(e.target.value)}
            />

            <button onClick={getSummary}>
              {loading ? "Generating..." : "Generate Summary"}
            </button>

          </div>

        </div>

        {/* Empty State */}
        {!summary && !loading && (
          <div className="empty-summary">

            <div className="empty-icon">
              🤖
            </div>

            <h2>
              AI Member Summary
            </h2>

            <p>
              Search for a member to view payment statistics,
              balances and an AI-generated summary.
            </p>

          </div>
        )}

        {/* Loading */}
        {loading && (
          <div className="loading-card">

            <div className="loader"></div>

            <h3>
              Generating AI Summary...
            </h3>

          </div>
        )}

        {/* Summary */}
        {summary?.stats && !loading && (
          <>
            <div className="member-header">

              <div>

                <span className="member-tag">
                  Member
                </span>

                <h2>
                  {summary.memberName}
                </h2>

              </div>

            </div>

            <div className="stats-grid">

              <div className="stat-card">
                <span>Total Received</span>
                <h2>₹ {summary.stats?.totalReceived || 0}</h2>
              </div>

              <div className="stat-card">
                <span>Latest Balance</span>
                <h2>₹ {summary.stats?.latestBalance || 0}</h2>
              </div>

              <div className="stat-card">
                <span>Transactions</span>
                <h2>{summary.stats?.transactionCount || 0}</h2>
              </div>

              <div className="stat-card">
                <span>Last Payment</span>
                <h2>{summary.stats?.lastPaymentDate || "N/A"}</h2>
              </div>

            </div>

            <div className="ai-summary-card">

              <div className="ai-header">

                <div className="ai-icon">
                  🤖
                </div>

                <div>

                  <h3>
                    AI Generated Summary
                  </h3>

                  <p>
                    Smart Ledger AI Analysis
                  </p>

                </div>

              </div>

              <div className="summary-text">
                {summary?.summary || "No summary available"}
              </div>

            </div>

          </>
        )}

      </div>

    </>
  );
}

export default MemberSummary;