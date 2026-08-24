import { useState } from "react";
import API from "../services/api";
import "../styles/login.css";

function Login() {

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = async () => {

    try {

      const res = await API.post("/auth/login", {
        email,
        password
      });

      localStorage.setItem("token", res.data.token);
      localStorage.setItem(
        "staff",
        JSON.stringify(res.data.staff)
      );

      window.location.href = "/dashboard";

    } catch (error) {

      alert(
        error?.response?.data?.detail ||
        "Login Failed"
      );

    }

  };

  return (

    <div className="login-page">

      <div className="background-circle circle1"></div>
      <div className="background-circle circle2"></div>

      <div className="login-card">

        <div className="logo-box">

          <div className="logo-icon">
            ⬢
          </div>

          <h1>Smart Ledger AI</h1>

          <p>
            AI Powered Transaction Assistant
          </p>

        </div>

        <div className="input-group">

          <label>Email Address</label>

          <input
            type="email"
            placeholder="Enter your email"
            value={email}
            onChange={(e)=>setEmail(e.target.value)}
          />

        </div>

        <div className="input-group">

          <label>Password</label>

          <input
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e)=>setPassword(e.target.value)}
          />

        </div>

        <button
          className="login-btn"
          onClick={handleLogin}
        >
          Sign In
        </button>

      </div>

    </div>

  );

}

export default Login;