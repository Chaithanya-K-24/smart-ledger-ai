import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import API from "../services/api";

import {
  Chart as ChartJS,
  ArcElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";

import { Pie, Bar } from "react-chartjs-2";

import "../styles/Statistics.css";

ChartJS.register(
  ArcElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Tooltip,
  Legend
);

function Statistics() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStatistics();
  }, []);

  const loadStatistics = async () => {
    try {
      const res = await API.get("/api/statistics");
      setStats(res.data);
    } catch (error) {
      console.log(error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <>
        <Navbar />

        <div className="statistics-page">
          <div className="loading-box">
            <div className="loader"></div>
            <h2>Loading Analytics...</h2>
          </div>
        </div>
      </>
    );
  }

  const pieData = {
    labels: ["Active AMC", "Overdue AMC"],

    datasets: [
      {
        data: [
          stats?.activeAMC || 0,
          stats?.overdueAMC || 0,
        ],

        backgroundColor: [
          "#22c55e",
          "#ef4444",
        ],

        borderColor: "#ffffff",

        borderWidth: 2,
      },
    ],
  };

  const pendingData = {
    labels:
      stats?.pendingChart?.map(
        (item) => item.name
      ) || [],

    datasets: [
      {
        label: "Pending Amount",

        data:
          stats?.pendingChart?.map(
            (item) => item.amount
          ) || [],

        backgroundColor: [
          "#6366f1",
          "#7c3aed",
          "#8b5cf6",
          "#2563eb",
          "#06b6d4",
        ],

        borderRadius: 10,
      },
    ],
  };

  const chartOptions = {
    responsive: true,

    maintainAspectRatio: false,

    plugins: {
      legend: {
        position: "top",

        labels: {
          color: "#334155",

          font: {
            size: 14,
            weight: "bold",
          },
        },
      },
    },

    scales: {
      x: {
        ticks: {
          color: "#334155",
        },

        grid: {
          color: "#eef2ff",
        },
      },

      y: {
        beginAtZero: true,

        ticks: {
          color: "#334155",
        },

        grid: {
          color: "#eef2ff",
        },
      },
    },
  };

  return (
    <>
      <Navbar />

      <div className="statistics-page">

        <div className="statistics-header">

          <span className="header-badge">
            Smart Ledger AI
          </span>

          <h1>
            Analytics Dashboard
          </h1>

          <p>
            View AMC status distribution and pending member
            collections with real-time analytics.
          </p>

        </div>

        <div className="chart-grid">

          <div className="chart-card">

            <div className="card-top">

              <div>

                <h3>
                  AMC Status Distribution
                </h3>

                <span>
                  Active vs Overdue Members
                </span>

              </div>

            </div>

            <div className="chart-container pie-box">

              <Pie
                data={pieData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                }}
              />

            </div>

          </div>

          <div className="chart-card">

            <div className="card-top">

              <div>

                <h3>
                  Pending Amount By Member
                </h3>

                <span>
                  Top Members with Pending Payments
                </span>

              </div>

            </div>

            <div className="chart-container">

              <Bar
                data={pendingData}
                options={chartOptions}
              />

            </div>

          </div>

        </div>

      </div>

    </>
  );
}

export default Statistics;