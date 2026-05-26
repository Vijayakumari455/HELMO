
document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("form[data-auth]");
  if(!form) return;

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    hideAlert("#msg");

    const mode = form.getAttribute("data-auth");
    const data = Object.fromEntries(new FormData(form).entries());

    if(mode === "login"){
      if(!data.officerId?.trim() || !data.password?.trim()){
        return setAlert("#msg","Please enter Officer ID and Password.");
      }
      saveSession("officer", {
        name: data.officerId === "5678" ? "Katuri Vijayakumari" : ("Officer " + data.officerId),
        officerId: data.officerId,
        dept: "Traffic Police",
        designation: "Traffic Officer",
        email: "officer@helmo.gov.in"
      });
      window.location.href = "officer-dashboard.html";
    }

    if(mode === "register"){
      const required = ["fullName","officerId","email","mobile","password","confirmPassword","aadhaar","department","designation"];
      for(const k of required){
        if(!data[k] || !String(data[k]).trim()){
          return setAlert("#msg","Please fill all fields.");
        }
      }
      if(data.password !== data.confirmPassword){
        return setAlert("#msg","Passwords do not match.");
      }
      setAlert("#msg","Registration Successful","success");
      setTimeout(()=> window.location.href="officer-login.html", 900);
    }
  });

  // Officer Forgot Password (OTP via Email) - Frontend demo
  const forgotOfficer = document.querySelector("[data-forgot-officer]");
  const oModal = document.getElementById("officerForgotModal");

  function openOfficerModal(){
    if(!oModal) return;
    oModal.classList.add("show");
    oModal.setAttribute("aria-hidden","false");
    hideAlert("#officerOtpMsg");
  }
  function closeOfficerModal(){
    if(!oModal) return;
    oModal.classList.remove("show");
    oModal.setAttribute("aria-hidden","true");
  }

  if(forgotOfficer){
    forgotOfficer.addEventListener("click", (e) => {
      e.preventDefault();
      openOfficerModal();
    });
  }

  if(oModal){
    oModal.addEventListener("click", (e) => {
      const closeId = e.target?.getAttribute?.("data-close");
      if(closeId === "officerForgotModal") closeOfficerModal();
    });
    document.addEventListener("keydown", (e) => {
      if(e.key === "Escape" && oModal.classList.contains("show")) closeOfficerModal();
    });

    const sendBtn = document.getElementById("sendOfficerOtpBtn");
    const verifyBtn = document.getElementById("verifyOfficerOtpBtn");
    const ofpId = document.getElementById("ofpOfficerId");
    const ofpEmail = document.getElementById("ofpEmail");
    const ofpOtp = document.getElementById("ofpOtp");

    if(sendBtn){
      sendBtn.addEventListener("click", () => {
        const id = ofpId?.value?.trim();
        const em = ofpEmail?.value?.trim();
        if(!id){
          return setAlert("#officerOtpMsg","Please enter your Officer ID.","error");
        }
        if(!em || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)){
          return setAlert("#officerOtpMsg","Please enter your official email address.","error");
        }
        setAlert("#officerOtpMsg","OTP sent to your official email. Please check your inbox/spam folder.","success");
      });
    }

    if(verifyBtn){
      verifyBtn.addEventListener("click", () => {
        const otp = ofpOtp?.value?.trim();
        if(!otp || otp.length !== 6 || !/^[0-9]+$/.test(otp)){
          return setAlert("#officerOtpMsg","Please enter the 6-digit OTP.","error");
        }
        setAlert("#officerOtpMsg","OTP verified successfully. You can now reset your password.","success");
        setTimeout(() => closeOfficerModal(), 900);
      });
    }
  }

});
