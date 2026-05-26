import { useState, useEffect } from "react"; 
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";
import socialMediaImg from "../assets/socialmedia.png";
import { FaEye, FaEyeSlash } from "react-icons/fa";

function Login() {
  const [isForgot, setIsForgot] = useState(false);

  const [identifier, setIdentifier] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [showNewPassword, setShowNewPassword] = useState(false);

  const [otp, setOtp] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [showOtp, setShowOtp] = useState(false);

  const [timer, setTimer] = useState(0);

  const navigate = useNavigate();

  useEffect(() => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  }, []);

  // ⏳ TIMER LOGIC
  useEffect(() => {
    let interval;
    if (timer > 0) {
      interval = setInterval(() => {
        setTimer((prev) => prev - 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [timer]);

  // =========================
  // LOGIN FUNCTION
  // =========================
  const handleLogin = async (e) => {
    e.preventDefault();

    if (!identifier.trim() || !password.trim()) {
      alert("Please enter email/phone and password");
      return;
    }

    try {
      const response = await fetch("http://localhost:8000/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          identifier: identifier.trim(),
          password: password.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        alert(data.detail);
        return;
      }

      localStorage.setItem("token", data.access_token);

      localStorage.setItem("user", JSON.stringify(data.user));

      alert("Login Successful!");

      setTimeout(() => {
        if (["ADMIN", "SUPER_ADMIN"].includes(data.user.role)) {
          navigate("/dashboard", { replace: true });
        } else {
          navigate("/home", { replace: true });
        }
      }, 100);

    } catch {
      alert("Server error");
    }
  };

  // =========================
  // FORGOT PASSWORD
  // =========================
  const handleForgot = async (e) => {
    e.preventDefault();

    try {
      if (!showOtp) {
        // SEND OTP
        const res = await fetch("http://localhost:8000/forgot-password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email }),
        });

        const data = await res.json();

        if (!res.ok) {
          alert(data.detail);
          return;
        }

        alert("OTP sent!");
        setShowOtp(true);
        setTimer(30); // ⏳ start timer

      } else {
        // RESET PASSWORD
        const res = await fetch("http://localhost:8000/reset-password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email,
            otp,
            new_password: newPassword,
          }),
        });

        const data = await res.json();

        if (!res.ok) {
          alert(data.detail);
          return;
        }

        alert("Password reset successful!");

        setIsForgot(false);
        setShowOtp(false);
        setOtp("");
        setNewPassword("");
        setEmail("");
        setTimer(0);
      }
    } catch {
      alert("Something went wrong");
    }
  };

  // 🔁 RESEND OTP
  const handleResendOtp = async () => {
    try {
      const res = await fetch("http://localhost:8000/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });

      const data = await res.json();

      if (!res.ok) {
        alert(data.detail);
        return;
      }

      alert("OTP resent!");
      setTimer(30);

    } catch {
      alert("Failed to resend OTP");
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">

        <div className="login-form-section">
          <h2 className="login-title">
            {isForgot ? "Reset Password" : "Login"}
          </h2>

          {!isForgot ? (
            <form onSubmit={handleLogin}>

              <input
                type="text"
                className="form-control login-input"
                placeholder="Email or Phone Number"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
              />

              {/* PASSWORD */}
              <div style={{ position: "relative" }}>
                <input
                  type={showPassword ? "text" : "password"}
                  className="form-control login-input"
                  placeholder="Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <span
                  onClick={() => setShowPassword(!showPassword)}
                  style={eyeStyle}
                >
                  {showPassword ? <FaEyeSlash /> : <FaEye />}
                </span>
              </div>

              <div className="text-end mb-3">
                <span
                  className="forgot-link"
                  onClick={() => setIsForgot(true)}
                >
                  Forgot Password?
                </span>
              </div>

              <button className="btn btn-primary w-100 login-btn">
                Login
              </button>
            </form>
          ) : (
            <form onSubmit={handleForgot}>

              <input
                type="email"
                className="form-control login-input"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />

              {showOtp && (
                <>
                  <input
                    type="text"
                    className="form-control login-input"
                    placeholder="Enter OTP"
                    value={otp}
                    onChange={(e) => setOtp(e.target.value)}
                  />

                  {/* NEW PASSWORD WITH EYE */}
                  <div style={{ position: "relative" }}>
                    <input
                      type={showNewPassword ? "text" : "password"}
                      className="form-control login-input"
                      placeholder="New Password"
                      value={newPassword}
                      onChange={(e) => setNewPassword(e.target.value)}
                    />
                    <span
                      onClick={() => setShowNewPassword(!showNewPassword)}
                      style={eyeStyle}
                    >
                      {showNewPassword ? <FaEyeSlash /> : <FaEye />}
                    </span>
                  </div>

                  {/* ⏳ TIMER / RESEND */}
                  <div style={{ textAlign: "right", marginBottom: "10px" }}>
                    {timer > 0 ? (
                      <small>Resend OTP in {timer}s</small>
                    ) : (
                      <span
                        style={{ color: "#0d6efd", cursor: "pointer" }}
                        onClick={handleResendOtp}
                      >
                        Resend OTP
                      </span>
                    )}
                  </div>
                </>
              )}

              <button className="btn btn-warning w-100 login-btn">
                {showOtp ? "Reset Password" : "Send OTP"}
              </button>

              <p
                className="text-center mt-3 back-link"
                onClick={() => {
                  setIsForgot(false);
                  setShowOtp(false);
                  setTimer(0);
                }}
                style={{ cursor: "pointer" }}
              >
                Back to Login
              </p>
            </form>
          )}

          {!isForgot && (
            <p className="text-center mt-4">
              New user? <Link to="/signup">Create an account</Link>
            </p>
          )}
        </div>

        <div className="login-brand-section">
          <img src={socialMediaImg} alt="Logo" className="brand-logo" />
          <h3>OMNI PLATFORM</h3>
          <p>Your all-in-one commerce solution</p>
        </div>

      </div>
    </div>
  );
}

// 👁️ STYLE
const eyeStyle = {
  position: "absolute",
  right: "15px",
  top: "50%",
  transform: "translateY(-50%)",
  cursor: "pointer",
  fontSize: "18px",
  color: "#555"
};

export default Login;