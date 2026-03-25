import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";
import socialMediaImg from "../assets/socialmedia.png";

function Login() {
  const [isForgot, setIsForgot] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  // =========================
  // LOGIN FUNCTION (FIXED)
  // =========================
  const handleLogin = async (e) => {
    e.preventDefault();

    if (!email.trim() || !password.trim()) {
      alert("Please enter email and password");
      return;
    }

    try {
      // Clear old session
      localStorage.removeItem("token");
      localStorage.removeItem("user");

      const response = await fetch("http://localhost:8000/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email.trim(),
          password: password.trim(),
        }),
      });

      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error("Invalid server response");
      }

      if (!response.ok) {
        alert(data.detail || "Invalid email or password");
        return;
      }

      // =========================
      // SAVE TOKEN
      // =========================
      const token = data.access_token;

      if (!token) {
        alert("Token not received from server");
        return;
      }

      localStorage.setItem("token", token);

      // =========================
      // SAVE USER DATA
      // =========================
      const userData = {
        id: data.user?.id || null,
        name: data.user?.name || "User",
        email: data.user?.email || email,
        contact_number: data.user?.contact_number || "",
        role: data.user?.role || "USER",
      };

      localStorage.setItem("user", JSON.stringify(userData));

      console.log("Logged in user:", userData);

      alert("Login Successful!");

      // =========================
      // ROLE BASED REDIRECT (FIXED)
      // =========================
      if (["ADMIN", "SUPER_ADMIN"].includes(userData.role)) {
        navigate("/dashboard", { replace: true });
      } else {
        navigate("/home", { replace: true });
      }

    } catch (error) {
      console.error("Login Error:", error);
      alert("Server error. Please try again.");
    }
  };

  // =========================
  // RESET PASSWORD (Frontend only)
  // =========================
  const handleReset = (e) => {
    e.preventDefault();

    if (!email.trim()) {
      alert("Please enter your email");
      return;
    }

    alert("Password reset feature coming soon!");
    setIsForgot(false);
  };

  return (
    <div className="login-page">
      <div className="login-container">

        {/* LEFT SIDE — FORM */}
        <div className="login-form-section">
          <h2 className="login-title">
            {isForgot ? "Reset Password" : "Login"}
          </h2>

          {!isForgot ? (
            <form onSubmit={handleLogin}>

              <input
                type="email"
                className="form-control login-input"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />

              <input
                type="password"
                className="form-control login-input"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />

              <div className="text-end mb-3">
                <span
                  className="forgot-link"
                  onClick={() => setIsForgot(true)}
                >
                  Forgot Password?
                </span>
              </div>

              <button type="submit" className="btn btn-primary w-100 login-btn">
                Login
              </button>
            </form>
          ) : (
            <form onSubmit={handleReset}>

              <input
                type="email"
                className="form-control login-input"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />

              <button type="submit" className="btn btn-warning w-100 login-btn">
                Send Reset Link
              </button>

              <p
                className="text-center mt-3 back-link"
                onClick={() => setIsForgot(false)}
                style={{ cursor: "pointer" }}
              >
                Back to Login
              </p>
            </form>
          )}

          {!isForgot && (
            <p className="text-center mt-4">
              New user?{" "}
              <Link to="/signup" className="create-link">
                Create an account
              </Link>
            </p>
          )}
        </div>

        {/* RIGHT SIDE — BRAND PANEL */}
        <div className="login-brand-section">
          <img src={socialMediaImg} alt="Logo" className="brand-logo" />
          <h3>OMNI PLATFORM</h3>
          <p>Your all-in-one commerce solution</p>
        </div>

      </div>
    </div>
  );
}

export default Login;