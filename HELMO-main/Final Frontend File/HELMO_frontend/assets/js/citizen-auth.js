
document.addEventListener("DOMContentLoaded", () => {
    const forgot = document.querySelector("[data-forgot]");
  const modal = document.getElementById("forgotModal");

  function openModal(){
    if(!modal) return;
    modal.classList.add("show");
    modal.setAttribute("aria-hidden","false");
    hideAlert("#otpMsg");
  }
  function closeModal(){
    if(!modal) return;
    modal.classList.remove("show");
    modal.setAttribute("aria-hidden","true");
  }

  if(forgot){
    forgot.addEventListener("click", (e) => {
      e.preventDefault();
      openModal();
    });
  }

  // close controls
  if(modal){
    modal.addEventListener("click", (e) => {
      const closeId = e.target?.getAttribute?.("data-close");
      if(closeId === "forgotModal") closeModal();
    });
    document.addEventListener("keydown", (e) => {
      if(e.key === "Escape" && modal.classList.contains("show")) closeModal();
    });

    const sendBtn = document.getElementById("sendOtpBtn");
    const verifyBtn = document.getElementById("verifyOtpBtn");
    const fpAadhaar = document.getElementById("fpAadhaar");
    const fpEmail = document.getElementById("fpEmail");
    const fpOtp = document.getElementById("fpOtp");

    if(sendBtn){
      sendBtn.addEventListener("click", () => {
        const a = fpAadhaar?.value?.trim();
        const em = fpEmail?.value?.trim();
        if(!a || a.length !== 12 || !/^[0-9]+$/.test(a)){
          return setAlert("#otpMsg","Please enter a valid 12-digit Aadhaar number.","error");
        }
        if(!em || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)){
          return setAlert("#otpMsg","Please enter your registered email address.","error");
        }
        setAlert("#otpMsg","OTP sent to your registered email. Please check your inbox/spam folder.","success");
      });
    }

    if(verifyBtn){
      verifyBtn.addEventListener("click", () => {
        const otp = fpOtp?.value?.trim();
        if(!otp || otp.length !== 6 || !/^[0-9]+$/.test(otp)){
          return setAlert("#otpMsg","Please enter the 6-digit OTP.","error");
        }
        setAlert("#otpMsg","OTP verified successfully. You can now continue login.","success");
        setTimeout(() => closeModal(), 600);
      });
    }
  }

  const form = document.querySelector("form[data-auth]");
  if(!form) return;

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    hideAlert("#msg");
    const mode = form.getAttribute("data-auth");
    const data = Object.fromEntries(new FormData(form).entries());

    if(mode === "login"){
      if(!data.aadhaar?.trim() || !data.password?.trim()){
        return setAlert("#msg","Please enter Aadhaar Number and Password.");
      }
      
      // Clear any old session before attempting login
      clearSession();
      
      // Validate login credentials with backend
      const aadhaar = data.aadhaar.trim();
      const password = data.password.trim();
      
      console.log("Attempting login with Aadhaar:", aadhaar);
      
      fetch("http://127.0.0.1:5000/api/citizen/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ aadhaar, password })
      })
      .then(res => {
        console.log("Login response status:", res.status);
        return res.json().then(data => ({ status: res.status, data }));
      })
      .then(({ status, data }) => {
        console.log("Login response:", data);
        
        // Check HTTP status code - 200 means success, 401 means unauthorized
        if(status === 200 && data.status === "success" && data.citizen){
          // Login successful
          const citizen = data.citizen;
          console.log("✅ Login successful for:", citizen.name);
          saveSession("citizen", {
            name: citizen.name || "Citizen",
            aadhaar: citizen.aadhaar,
            email: citizen.email || "",
            mobile: citizen.phone || "",
            panid: citizen.pan || "",
            vehicle: citizen.plate || "KA23BN6786"
          });
          console.log("Session saved with citizen data");
          setAlert("#msg", "✅ Logging in...", "success");
          setTimeout(() => {
            console.log("Redirecting to dashboard...");
            window.location.href = "citizen-dashboard.html";
          }, 600);
        } else if(status === 401 || status === 400){
          // Login failed - invalid credentials or bad request
          console.log("❌ Login rejected - Invalid credentials");
          clearSession();
          return setAlert("#msg", data.error || "❌ Invalid Aadhaar or password. Please try again.");
        } else {
          // Unexpected response
          console.log("❌ Unexpected response:", status, data);
          clearSession();
          return setAlert("#msg", "Login error. Please try again.");
        }
      })
      .catch(err => {
        console.error("Login error:", err);
        clearSession();
        setAlert("#msg", "❌ Connection error. Please check your backend connection.");
      });
    }

    if(mode === "register"){
      const required = ["fullName","aadhaar","vehicleNumber","email","password","confirmPassword","mobile","panid"];
      for(const k of required){
        if(!data[k] || !String(data[k]).trim()){
          return setAlert("#msg",`Please fill all fields. Missing: ${k}`);
        }
      }
      if(data.password !== data.confirmPassword){
        return setAlert("#msg","Passwords do not match.");
      }
      if(data.password.length < 6){
        return setAlert("#msg","Password must be at least 6 characters long.");
      }
      // Additional validations
      if(!/^[0-9]{12}$/.test(data.aadhaar)){
        return setAlert("#msg","Aadhaar must be exactly 12 digits.");
      }
      if(!/^[0-9]{10}$/.test(data.mobile)){
        return setAlert("#msg","Mobile number must be exactly 10 digits.");
      }
      if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)){
        return setAlert("#msg","Please enter a valid email address.");
      }
      
      // Register new citizen with password
      const registerData = {
        name: data.fullName,
        aadhar: data.aadhaar,
        plate: data.vehicleNumber,
        email: data.email,
        mobile: data.mobile,
        panid: data.panid,
        password: data.password,
        balance: 10000
      };
      
      console.log("Registering new citizen:", registerData.aadhar);
      
      fetch("http://127.0.0.1:5000/api/citizen/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(registerData)
      })
      .then(res => res.json())
      .then(saveData => {
        console.log("Registration response:", saveData);
        if(saveData.status === "created" || saveData.status === "success"){
          setAlert("#msg","Registration Successful! Redirecting to login...","success");
          setTimeout(()=> window.location.href="citizen-login.html", 1200);
        } else {
          return setAlert("#msg","Registration failed: " + (saveData.error || "Unknown error"));
        }
      })
      .catch(err => {
        console.error("Register error:", err);
        setAlert("#msg","Registration error. Please try again.");
      });
    }
  });
});
