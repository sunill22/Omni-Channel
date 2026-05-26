import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import "./Signup.css";
import socialImg from "../assets/social.jpeg";
import API from "../api";
import PhoneInput from "react-phone-input-2";
import "react-phone-input-2/lib/style.css";
import { FaEye, FaEyeSlash } from "react-icons/fa"; // ✅ ADDED

function Signup() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    name: "",
    email: "",
    dob: "",
    password: "",
    confirmPassword: ""
  });

  const [otp, setOtp] = useState("");
  const [showOtpField, setShowOtpField] = useState(false);
  const [registeredEmail, setRegisteredEmail] = useState("");
  const [contactNumber, setContactNumber] = useState("");

  // ✅ NEW STATES
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  // =========================
  // STEP 1 — REGISTER USER
  // =========================
  const handleSignup = async (e) => {
    e.preventDefault();

    if (!formData.name || !formData.email || !formData.password || !formData.dob) {
      alert("Please fill all fields");
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      alert("Passwords do not match");
      return;
    }

    try {
      const response = await API.post("/register", {
        name: formData.name,
        email: formData.email,
        contact_number: contactNumber,
        password: formData.password,
        dob: formData.dob
      });

      alert(response.data.message || "OTP sent to your email");

      setShowOtpField(true);
      setRegisteredEmail(formData.email);

    } catch (err) {
      alert(err.response?.data?.detail || "Registration failed");
    }
  };

  // =========================
  // STEP 2 — VERIFY OTP
  // =========================
  const handleVerifyOtp = async () => {
    if (!otp) {
      alert("Please enter OTP");
      return;
    }

    try {
      const response = await API.post("/verify-otp", {
        email: registeredEmail,
        otp: otp
      });

      alert(response.data.message || "Account verified successfully");

      navigate("/login");

    } catch (err) {
      alert(err.response?.data?.detail || "OTP verification failed");
    }
  };

  return (
    <div className="signup-page">
      <div className="signup-container">

        <div className="signup-form-section">
          <h2 className="signup-title">Create Account</h2>

          <form onSubmit={handleSignup}>
            <input
              type="text"
              name="name"
              className="form-control signup-input"
              placeholder="Full Name"
              value={formData.name}
              onChange={handleChange}
              disabled={showOtpField}
            />

            <input
              type="email"
              name="email"
              className="form-control signup-input"
              placeholder="Email"
              value={formData.email}
              onChange={handleChange}
              disabled={showOtpField}
            />

            <input
              type="date"
              name="dob"
              className="form-control signup-input"
              value={formData.dob}
              onChange={handleChange}
              disabled={showOtpField}
            />

            <PhoneInput
              country={"in"}
              value={contactNumber}
              onChange={(phone) => setContactNumber(phone)}
              inputStyle={{ width: "100%", height: "45px" }}
              containerStyle={{ width: "100%" }}
              disabled={showOtpField}
            />

            {/* 🔥 PASSWORD FIELD */}
            <div className="password-wrapper">
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                className="form-control signup-input"
                placeholder="Password"
                value={formData.password}
                onChange={handleChange}
                disabled={showOtpField}
              />
              <span
                className="password-icon"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? <FaEyeSlash /> : <FaEye />}
              </span>
            </div>

            {/* 🔥 CONFIRM PASSWORD FIELD */}
            <div className="password-wrapper" style={{ marginTop: "10px" }}>
              <input
                type={showConfirmPassword ? "text" : "password"}
                name="confirmPassword"
                className="form-control signup-input"
                placeholder="Confirm Password"
                value={formData.confirmPassword}
                onChange={handleChange}
                disabled={showOtpField}
              />
              <span
                className="password-icon"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
              >
                {showConfirmPassword ? <FaEyeSlash /> : <FaEye />}
              </span>
            </div>

            {!showOtpField && (
              <button type="submit" className="btn btn-primary w-100 signup-btn">
                Sign Up
              </button>
            )}
          </form>

          {showOtpField && (
            <div className="mt-3">
              <input
                type="text"
                className="form-control signup-input"
                placeholder="Enter OTP"
                value={otp}
                onChange={(e) => setOtp(e.target.value)}
              />

              <button
                className="btn btn-success w-100 signup-btn mt-2"
                onClick={handleVerifyOtp}
              >
                Verify OTP
              </button>
            </div>
          )}

          <p className="text-center mt-4">
            Already have an account?{" "}
            <Link to="/login" className="login-link">
              Login
            </Link>
          </p>
        </div>

        <div className="signup-brand-section">
          <img src={socialImg} alt="Brand Visual" className="brand-logo" />
          <h3>OMNI PLATFORM</h3>
          <p>Your all-in-one commerce solution</p>
        </div>

      </div>
    </div>
  );
}

export default Signup;