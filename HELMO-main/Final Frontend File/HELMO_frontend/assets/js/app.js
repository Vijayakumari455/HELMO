
function qs(sel, root=document){ return root.querySelector(sel); }
function qsa(sel, root=document){ return Array.from(root.querySelectorAll(sel)); }

function setAlert(targetSel, message, type="error"){
  const el = qs(targetSel);
  if(!el) return;
  el.classList.remove("success");
  if(type === "success") el.classList.add("success");
  el.textContent = message;
  el.style.display = "block";
}

function hideAlert(targetSel){
  const el = qs(targetSel);
  if(!el) return;
  el.style.display = "none";
}

function saveSession(role, profile){
  localStorage.setItem("helmo_role", role);
  localStorage.setItem("helmo_profile", JSON.stringify(profile || {}));
}

function getSession(){
  const role = localStorage.getItem("helmo_role");
  let profile = {};
  try{ profile = JSON.parse(localStorage.getItem("helmo_profile") || "{}"); }catch(e){}
  return { role, profile };
}

function clearSession(){
  localStorage.removeItem("helmo_role");
  localStorage.removeItem("helmo_profile");
}

function protect(role){
  const s = getSession();
  if(s.role !== role){
    window.location.href = "index.html";
  }
}

function fmtDT(d){
  const dt = d instanceof Date ? d : new Date(d);
  return dt.toLocaleString();
}
