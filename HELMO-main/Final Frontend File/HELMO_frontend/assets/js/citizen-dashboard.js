
document.addEventListener("DOMContentLoaded", () => {
  protect("citizen");
  let {profile} = getSession();
  console.log("Citizen dashboard loaded. Session profile:", JSON.stringify(profile));

  // Function to update all profile display elements
  function updateProfileDisplay(currentProfile) {
    console.log("Updating profile display for:", currentProfile.name, currentProfile.aadhaar);
    // Update all elements that display the name/sub (top-right and profile card)
    const nameEls = qsa("[data-name]");
    const subEls = qsa("[data-sub]");
    nameEls.forEach(el => el.textContent = currentProfile.name || "Citizen");
    subEls.forEach(el => el.textContent = `Aadhaar • ${currentProfile.aadhaar || "—"}`);
    
    const pfEmailView = qs('#pf_email_view');
    if(pfEmailView) pfEmailView.textContent = currentProfile.email || '—';
  }
  
  // Video evidence modal controls
  window.viewEvidence = async function(videoRefEncoded){
    try{
      const videoRef = decodeURIComponent(videoRefEncoded || '');
      const modal = qs('#evidenceModal');
      const videoEl = qs('#evidenceVideo');
      const msg = qs('#evidenceMsg');
      if(!modal || !videoEl) return alert('Video player not available');

      // Clear previous source
      try{ videoEl.pause(); videoEl.removeAttribute('src'); videoEl.load(); }catch(e){}
      msg.textContent = '';

      if(!videoRef){
        msg.textContent = 'Video not available yet.';
        modal.style.display = 'block';
        return;
      }

      // Build URL - accept full URL or filename
      let url = videoRef;
      if(!/^https?:\/\//i.test(videoRef)){
        // assume backend video endpoint
        url = `http://127.0.0.1:5000/api/video/${videoRef}`;
      }

      modal.style.display = 'block';

      // Immediate attempt: if videoRef looks like demo filename (12.mp4/22.mp4), prefer direct URL
      // Map simple demo names to actual annotated output files produced by server
      const demoMap = { '12.mp4': 'http://127.0.0.1:5000/api/video/output_12.mp4', '22.mp4': 'http://127.0.0.1:5000/api/video/output_22.mp4' };
      if(demoMap[videoRef]){
        const direct = demoMap[videoRef];
        try{
          videoEl.src = direct;
          videoEl.load();
          await videoEl.play().catch(()=>{});
          modal.style.display = 'block';
          return;
        }catch(e){
          console.warn('Direct demo playback failed, will fallback to probing:', e);
          // open in new tab as fallback so user can play externally
          try{ window.open(direct, '_blank'); }catch(_){ }
        }
      }

      // Probe for most-playable candidate (prefer .mp4), then fetch->blob and play
      async function tryHead(u){
        try{ const r = await fetch(u, {method:'HEAD'}); return r && r.ok; }catch(e){ return false; }
      }

      // Build candidate URLs: favor mp4 then avi then raw
      const candidates = [];
      // if videoRef already contains protocol or extension, try it first
      if(/^https?:\/\//i.test(videoRef)){
        candidates.push(url);
        // try replacing extension
        if(!/\.(mp4|avi|mov|mkv)$/i.test(videoRef)){
          candidates.push(url + '.mp4', url + '.avi');
        }
      } else {
        // no protocol - assume backend endpoint
        if(/\.(mp4|avi|mov|mkv)$/i.test(videoRef)){
          candidates.push(`http://127.0.0.1:5000/api/video/${videoRef}`);
        } else {
          candidates.push(`http://127.0.0.1:5000/api/video/${videoRef}.mp4`);
          candidates.push(`http://127.0.0.1:5000/api/video/${videoRef}.avi`);
          candidates.push(`http://127.0.0.1:5000/api/video/${videoRef}`);
        }
      }

      let chosen = null;
      for(const c of candidates){
        // quick HEAD check to see if file exists
        // some servers may not support HEAD; skip on failure
        try{
          const ok = await tryHead(c);
          if(ok){ chosen = c; break; }
        }catch(e){ }
      }
      if(!chosen) chosen = url; // fallback to original

      try{
        const r = await fetch(chosen);
        if(!r.ok) throw new Error('HTTP ' + r.status);
        const blob = await r.blob();
        const blobUrl = URL.createObjectURL(blob);
        videoEl.src = blobUrl;
        videoEl.load();
        await videoEl.play().catch(()=>{});
        msg.textContent = '';
        setTimeout(()=>{ try{ URL.revokeObjectURL(blobUrl); }catch(e){} }, 60_000);
        return;
      }catch(err){
        console.warn('Fetch->blob failed for chosen URL, falling back to direct src:', err, chosen);
        try{
          videoEl.src = chosen;
          videoEl.load();
          await videoEl.play().catch(()=>{});
          msg.textContent = '';
          return;
        }catch(e){
          console.error('Direct src also failed', e);
          msg.textContent = 'Unable to load video. Please try again later.';
        }
      }
    }catch(e){ console.error('viewEvidence error', e); alert('Could not open video'); }
  };

  // Close modal binding
  const evidenceClose = qs('#evidenceClose');
  if(evidenceClose){
    evidenceClose.addEventListener('click', ()=>{
      const modal = qs('#evidenceModal');
      const videoEl = qs('#evidenceVideo');
      if(videoEl){ try{ videoEl.pause(); videoEl.removeAttribute('src'); videoEl.load(); }catch(e){} }
      if(modal) modal.style.display = 'none';
    });
  }

  // Initial display from session
  updateProfileDisplay(profile);

  // Fetch fresh profile from MongoDB immediately
  const aadhaar = (profile.aadhaar || "123456789012").trim();
  console.log("Fetching fresh profile from MongoDB for Aadhaar:", aadhaar);
  fetch(`http://127.0.0.1:5000/api/citizen/${encodeURIComponent(aadhaar)}`)
    .then(res => res.json())
    .then(data => {
      console.log("Fresh profile from MongoDB:", data);
      if(data.status === "found" && data.citizen){
        // Update profile with fresh data from MongoDB
        const freshProfile = {
          name: data.citizen.name,
          aadhaar: data.citizen.aadhaar,
          email: data.citizen.email,
          mobile: data.citizen.phone,
          panid: data.citizen.pan,
          vehicle: data.citizen.plate,
          balance: data.citizen.balance
        };
        profile = freshProfile;
        console.log("Profile updated with fresh MongoDB data:", profile);
        
        // Update session storage with fresh data
        saveSession("citizen", profile);
        
        // Update all display elements with fresh data
        updateProfileDisplay(profile);
      }
    })
    .catch(err => console.error("Error fetching fresh profile:", err));

  // citizen profile photo (frontend-only)
  const photoKey = `helmo_citizen_photo_${(profile.aadhaar || "default")}`;
  const avatarEls = qsa("[data-citizen-avatar]");
  function applyCitizenPhoto(dataUrl){
    const fallback = "assets/images/citizen.jpg";
    const finalUrl = dataUrl || fallback;
    avatarEls.forEach(el=>{
      el.style.backgroundImage = `url(${finalUrl})`;
      el.style.backgroundSize = "cover";
      el.style.backgroundPosition = "center";
      el.style.overflow = "hidden";
      const icon = el.querySelector("i");
      if(icon) icon.style.display = "none";
    });
  }
  const savedPhoto = localStorage.getItem(photoKey);
  if(savedPhoto){
    applyCitizenPhoto(savedPhoto);
  } else {
    // default citizen logo/photo
    applyCitizenPhoto("");
  }
  const photoInput = qs("#citizenPhotoInput");
  if(photoInput){
    photoInput.addEventListener("change", () => {
      const file = photoInput.files && photoInput.files[0];
      if(!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const dataUrl = String(reader.result || "");
        localStorage.setItem(photoKey, dataUrl);
        applyCitizenPhoto(dataUrl);
      };
      reader.readAsDataURL(file);
    });
  }



  const navLinks = qsa(".nav a[data-section]");
  const sections = qsa(".section");
  console.log("Nav links found:", navLinks.length, "Section panels found:", sections.length);

  function activate(id){
    console.log("Activating section:", id);
    navLinks.forEach(a => a.classList.toggle("active", a.getAttribute("data-section")===id));
    sections.forEach(s => s.classList.toggle("active", s.id===id));
    const title = qs("[data-page-title]");
    const desc = qs("[data-page-desc]");
    const meta = {
      overview: ["Dashboard", "A quick snapshot of your HELMO account."],
      profile: ["Profile", "Manage citizen biodata and bank details for payments."],
      vehicle: ["Vehicle Management", "Add and maintain your vehicle details, insurance and PUC."],
      rules: ["Traffic Rules & Safety Guidelines", "Key rules and safety tips to avoid penalties and stay safe."],
      notifications: ["Notifications & Alerts", "Messages related to fines, documents and account updates."],
      "auto-fines": ["Automatic Fine Detection", "Recently detected fines from traffic monitoring system. View most recent discoveries."],
      violations: ["Violation History", "Complete history of all violations and detections over time."],
      documents: ["Document Management", "Upload Aadhaar/RC/Insurance/PUC and track status."],
      support: ["Support", "Raise a support ticket and get common help tips."]
    };
    if(meta[id]){
      title.textContent = meta[id][0];
      desc.textContent = meta[id][1];
    }
  }

  navLinks.forEach(a => a.addEventListener("click", (e)=>{
    e.preventDefault();
    const target = a.getAttribute("data-section");
    console.log("Nav clicked:", target);
    activate(target);
  }));
  activate("overview");

  // KPI - fetch real violation count from backend
  const kVeh = qs("[data-kpi-vehicles]");
  const kDue = qs("[data-kpi-dues]");
  const kVio = qs("[data-kpi-violations]");
  if(kVeh) kVeh.textContent = "1";
  
  // Fetch violations count (use aadhaar from top-level variable)
  fetch(`http://127.0.0.1:5000/api/violations/${encodeURIComponent(aadhaar)}`)
    .then(res => res.json())
    .then(data => {
      const violCount = (data.violations || []).length;
      if(kVio) kVio.textContent = String(violCount);
      // Also update dues KPI to show pending violations count
      const pendingCount = (data.violations || []).filter(v => v.status === "Pending").length;
      if(kDue) kDue.textContent = String(pendingCount);
    })
    .catch(err => {
      console.error("Error fetching violation count:", err);
      if(kVio) kVio.textContent = "0";
      if(kDue) kDue.textContent = "0";
    });

  // notifications
  const notifBody = qs("#notifications");
  const notifBadge = qs("#notifCount");

  function updateNotifBadge(count){
    if(!notifBadge) return;
    if(count && count > 0){
      notifBadge.style.display = 'inline-block';
      notifBadge.textContent = String(count);
    } else {
      notifBadge.style.display = 'none';
    }
  }

  window.markNotificationRead = function(id){
    if(!id) return;
    fetch('http://127.0.0.1:5000/api/notifications/mark-read', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({id})
    })
    .then(r => r.json())
    .then(res => {
      if(res.status === 'ok'){
        const tr = document.querySelector(`tr[data-notif-id="${id}"]`);
        if(tr) tr.querySelector('td:last-child').innerHTML = '<span class="pill good">Read</span>';
        // decrement badge
        const cur = parseInt(notifBadge.textContent || '0') || 0;
        updateNotifBadge(Math.max(0, cur - 1));
      }
    })
    .catch(err => console.error('Mark read error', err));
  };
  if(notifBody){
    // Load notifications from backend
    notifBody.innerHTML = `<tr><td colspan="5" style="color:rgba(255,255,255,.65)"><i class="fa-solid fa-spinner"></i> Loading notifications...</td></tr>`;
    fetch(`http://127.0.0.1:5000/api/notifications/${encodeURIComponent(aadhaar)}`)
      .then(res => res.json())
      .then(data => {
        const recent = (data.recent || []);
        const history = (data.history || []);
        const all = recent.concat(history);
        if(all.length === 0){
          notifBody.innerHTML = `<tr><td colspan="5" style="color:rgba(255,255,255,.65)">No notifications.</td></tr>`;
          updateNotifBadge(0);
          return;
        }

        // render recent items only
        notifBody.innerHTML = recent.map(n => `
          <tr data-notif-id="${n.id}">
            <td><span class="pill ${n.message.toLowerCase().includes('violation')? 'bad' : 'warn'}">${n.message.toLowerCase().includes('violation')? 'Alert':'Info'}</span></td>
            <td>${n.message}</td>
            <td style="color: rgba(255,255,255,.72)">${n.plate || '—'}</td>
            <td>${new Date(n.timestamp).toLocaleString()}</td>
            <td><button class="btn secondary" type="button" onclick="markNotificationRead('${n.id}')">Mark read</button></td>
          </tr>
        `).join('');

        // Update unread badge count across recent + history
        const unread = all.filter(x => !x.read).length;
        updateNotifBadge(unread);
      })
      .catch(err => {
        console.error('Error fetching notifications:', err);
        notifBody.innerHTML = `<tr><td colspan="5" style="color:rgba(255,255,255,.65)">Unable to load notifications. Backend may be offline.</td></tr>`;
      });
  }

  // automatic fine detection (most recent fines)
  const autoFinesBody = qs("#autoFinesBody");
  if(autoFinesBody){
    autoFinesBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)"><i class="fa-solid fa-spinner"></i> Loading detected fines...</td></tr>`;

    fetch(`http://127.0.0.1:5000/api/violations/${encodeURIComponent(aadhaar)}`)
      .then(res => res.json())
      .then(data => {
        console.log("Auto-fines response:", data);
        const violations = data.violations || [];
        if(violations.length === 0){
          autoFinesBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)">No recent detected fines. Safe driving!</td></tr>`;
          return;
        }

        // Filter to only today's detections for the "Automatic Fine Detection" view
        function isSameDay(dateStr){
          if(!dateStr) return false;
          const d = new Date(dateStr);
          const now = new Date();
          return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth() && d.getDate() === now.getDate();
        }

        const todays = violations.filter(v => isSameDay(v.date));
        const toShow = todays.length ? todays : violations; // if none today, show all to avoid empty view

        const sorted = toShow.sort((a, b) => new Date(b.date) - new Date(a.date));
        autoFinesBody.innerHTML = sorted.map((v, idx) => {
          const detectionTime = v.date ? new Date(v.date) : new Date();
          const timeStr = detectionTime.toLocaleString();
          const status = (v.status || "Pending");
          const statusClass = status === 'Paid' ? 'good' : (status === 'Pending' ? 'warn' : 'bad');
          const statusIcon = status === 'Paid' ? '<i class="fa-solid fa-check"></i>' : (status === 'Pending' ? '<i class="fa-solid fa-clock"></i>' : '<i class="fa-solid fa-triangle-exclamation"></i>');
          // Determine video filename: prefer explicit v.video, else map known plates to demo files
          let videoFile = v.video || '';
          if(!videoFile){
            const plate = (v.plate || '').toUpperCase();
            if(plate === 'TN05AT7024') videoFile = '12.mp4';
            else if(plate === 'KL09403439') videoFile = '22.mp4';
          }
          const videoEnc = encodeURIComponent(videoFile || '');
          // Build direct URL to backend video. Prefer output_*.mp4 naming for server-produced files.
          let videoUrl = '';
          if(videoFile){
            if(videoFile === '12.mp4') videoUrl = 'http://127.0.0.1:5000/api/video/output_12.mp4';
            else if(videoFile === '22.mp4') videoUrl = 'http://127.0.0.1:5000/api/video/output_22.mp4';
            else if(videoFile.startsWith('output_')) videoUrl = `http://127.0.0.1:5000/api/video/${videoFile}`;
            else videoUrl = `http://127.0.0.1:5000/api/video/${videoFile}`;
          }
          return `
              <tr>
                <td><strong>${timeStr}</strong></td>
                <td><code>${v.plate || "—"}</code></td>
                <td><span class="pill bad"><i class="fa-solid fa-helmet-safety"></i> ${v.violation || "Helmet Not Detected"}</span></td>
                <td><strong style="color:#ff6b6b">₹ ${v.amount || 0}</strong></td>
                <td><span class="pill ${statusClass}">${statusIcon} ${status}</span></td>
                <td>${videoUrl ? `<a class="small-link" href="${videoUrl}" target="_blank" rel="noopener"><i class="fa-solid fa-video"></i> View</a>` : '<span style="color:rgba(255,255,255,.6)">Processing...</span>'}</td>
                <td>${idx === 0 ? '<span class="pill" style="background:#ff006e;border:0">🔔 NEW</span>' : '<button class="btn secondary" type="button" style="padding:.35rem .5rem;border-radius:8px;font-size:.8rem">Acknowledge</button>'}</td>
              </tr>
            `;
        }).join("");
      })
      .catch(err => {
        console.error("Error fetching auto-fines:", err);
        autoFinesBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)">Unable to load detected fines. Backend may be offline.</td></tr>`;
      });
  }

  // violations history - fetch from backend
  const violBody = qs("#violationsHistoryBody");
  if(violBody){
    // Fetch violations for this citizen from backend
    console.log("Fetching violations for Aadhaar:", aadhaar);
    violBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)"><i class="fa-solid fa-spinner"></i> Loading violation history...</td></tr>`;
    
    fetch(`http://127.0.0.1:5000/api/violations/${encodeURIComponent(aadhaar)}`)
      .then(res => res.json())
      .then(data => {
        console.log("Violations response:", data);
        const violations = data.violations || [];
        if(violations.length === 0){
          violBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)">No violation history recorded. Keep safe!</td></tr>`;
        } else {
          // Show oldest first (normal chronological order) for history view
          const sorted = violations.sort((a, b) => new Date(a.date) - new Date(b.date));
          
          violBody.innerHTML = sorted.map((v, idx) => {
            const detectionTime = v.date ? new Date(v.date) : new Date();
            const dateStr = detectionTime.toLocaleString();
            const status = (v.status || "Pending");
            const cls = status === 'Paid' ? 'good' : (status === 'Pending' ? 'warn' : 'bad');
            const icon = status === 'Paid' ? '<i class="fa-solid fa-check"></i>' : (status === 'Pending' ? '<i class="fa-solid fa-clock"></i>' : '<i class="fa-solid fa-triangle-exclamation"></i>');
            const statusHtml = `<td><span class="pill ${cls}">${icon} ${status}</span></td>`;
            // Determine video filename mapping if missing
            let videoFile = v.video || '';
            if(!videoFile){
              const plate = (v.plate || '').toUpperCase();
              if(plate === 'TN05AT7024') videoFile = '12.mp4';
              else if(plate === 'KL09403439') videoFile = '22.mp4';
            }
            const videoEnc = encodeURIComponent(videoFile || '');
            return `
              <tr>
                <td>${dateStr}</td>
                <td><span class="pill bad"><i class="fa-solid fa-helmet-safety"></i> ${v.violation || "Helmet Not Detected"}</span></td>
                <td><code>${v.plate || "—"}</code></td>
                <td><strong>₹ ${v.amount || 0}</strong></td>
                ${statusHtml}
                <td><a class="small-link" href="#" data-video="${videoEnc}" onclick="viewEvidence('${videoEnc}'); return false;"><i class="fa-solid fa-video"></i> View Video</a></td>
                <td><button class="btn secondary" type="button" style="padding:.35rem .5rem;border-radius:8px;font-size:.8rem">Details</button></td>
              </tr>
            `;
          }).join("");
        }
      })
      .catch(err => {
        console.error("Error fetching violations:", err);
        violBody.innerHTML = `<tr><td colspan="7" style="color:rgba(255,255,255,.65)">Unable to load violation history. Backend may be offline.</td></tr>`;
      });
  }

  // vehicles
  const vehicleForm = qs("#vehicleForm");
  const vehicleTable = qs("#vehicleTable");
  let vehicles = [
    {no: (profile.vehicle || "KA23BN6786").toUpperCase(), type:"Motorbike", model:"Honda Activa", color:"Red", insurance:"2026-12-30", puc:"2026-10-15"}
  ];
  function renderVehicles(){
    if(!vehicleTable) return;
    vehicleTable.innerHTML = vehicles.map(v=>`
      <tr>
        <td>${v.no}</td><td>${v.type}</td><td>${v.model}</td><td>${v.color}</td><td>${v.insurance}</td><td>${v.puc}</td>
      </tr>
    `).join("");
    if(kVeh) kVeh.textContent = String(vehicles.length);
  }
  renderVehicles();

  if(vehicleForm){
    vehicleForm.addEventListener("submit",(e)=>{
      e.preventDefault();
      const data = Object.fromEntries(new FormData(vehicleForm).entries());
      vehicles.unshift({
        no:(data.vehicleNumber||"").toUpperCase(),
        type:data.type||"Motorbike",
        model:data.model||"—",
        color:data.color||"—",
        insurance:data.insurance||"—",
        puc:data.puc||"—"
      });
      vehicleForm.reset();
      renderVehicles();
      alert("Vehicle added (frontend demo).");
    });
  }

  // profile save
  const profileForm = qs("#profileForm");
  if(profileForm){
      profileForm.addEventListener("submit",(e)=>{
        e.preventDefault();
        const formData = {
          name: qs("#pf_name").value.trim(),
          email: qs("#pf_email").value.trim(),
          aadhar: qs("#pf_aadhaar").value.trim(),
          mobile: qs("#pf_mobile").value.trim(),
          panid: qs("#pf_panid").value.trim(),
          plate: profile.vehicle || ""
        };

        // Client-side validation (show inline messages)
        if(!formData.name){ setAlert('#profileMsg','Please enter full name'); return; }
        if(!/^[0-9]{12}$/.test(formData.aadhar)){ setAlert('#profileMsg','Aadhaar must be 12 digits'); return; }
        if(!/^[0-9]{10}$/.test(formData.mobile)){ setAlert('#profileMsg','Mobile number must be 10 digits'); return; }
        if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)){ setAlert('#profileMsg','Please enter a valid email'); return; }

        console.log("Saving profile to MongoDB:", formData);

        // Save to MongoDB
        fetch("http://127.0.0.1:5000/api/citizen/save", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(formData)
        })
        .then(res => res.json())
        .then(data => {
          console.log("Profile save response from server:", data);
          if(data.status === "updated" || data.status === "created"){
            setAlert("#profileMsg", "Profile saved successfully!", "success");

            // Fetch fresh profile from server to ensure persisted data
            fetch(`http://127.0.0.1:5000/api/citizen/${encodeURIComponent(formData.aadhar)}`)
              .then(r => r.json())
              .then(resp => {
                if(resp.status === 'found' && resp.citizen){
                  const fresh = resp.citizen;
                  const updatedProfile = {
                    name: fresh.name || formData.name,
                    aadhaar: fresh.aadhaar || formData.aadhar,
                    email: fresh.email || formData.email,
                    mobile: fresh.phone || formData.mobile,
                    panid: fresh.pan || formData.panid,
                    vehicle: fresh.plate || formData.plate,
                    balance: fresh.balance || profile.balance || 0
                  };
                  // Save to session and update UI
                  saveSession("citizen", updatedProfile);
                  profile = updatedProfile;
                  updateProfileDisplay(profile);
                  console.log("Profile refreshed from server and session updated:", updatedProfile);
                } else {
                  console.warn('Saved but unable to retrieve fresh profile immediately', resp);
                }
              })
              .catch(err => console.error('Error fetching fresh profile after save:', err));

          } else {
            setAlert("#profileMsg", "Error saving profile: " + (data.error || "Unknown error"), "bad");
            console.error("Server returned error:", data);
          }
        })
        .catch(err => {
          console.error("Save error:", err);
          setAlert("#profileMsg", "Error saving profile. Check backend connection. Check console for details.", "bad");
        });
      });
    
    
  }

  // documents
  const docForm = qs("#docForm");
  const docTable = qs("#docTable tbody");
  let docs = [];
  function renderDocs(){
    if(!docTable) return;
    docTable.innerHTML = docs.length ? docs.map(d=>`
      <tr>
        <td>${d.type}</td>
        <td>${d.file}</td>
        <td>${d.when}</td>
        <td><a class="small-link" href="#" onclick="alert('Preview (demo).')">Preview</a></td>
        <td><span class="pill ${d.status==="Verified"?"good":(d.status==="Rejected"?"bad":"warn")}">${d.status}</span></td>
      </tr>
    `).join("") : `<tr><td colspan="5" style="color:rgba(255,255,255,.65)">No documents uploaded.</td></tr>`;
  }
  renderDocs();
  if(docForm){
    docForm.addEventListener("submit",(e)=>{
      e.preventDefault();
      const fd = new FormData(docForm);
      const type = fd.get("docType");
      const file = fd.get("docFile");
      docs.unshift({
        type,
        file: (file && file.name) ? file.name : "document.pdf",
        when: fmtDT(new Date()),
        status: "Under Review"
      });
      docForm.reset();
      renderDocs();
      alert("Document uploaded (frontend demo).");
    });
  }

  // support
  const supportForm = qs("#supportForm");
  if(supportForm){
    supportForm.addEventListener("submit",(e)=>{
      e.preventDefault();
      alert("Support ticket submitted. Our team will contact you (demo).");
      supportForm.reset();
    });
  }

  // logout
  const logout = qs("[data-logout]");
  if(logout){
    logout.addEventListener("click", ()=>{
      clearSession();
      window.location.href = "login-select.html";
    });
  }
});

// ============================================================================
// Download Violation History
// ============================================================================
function downloadViolationHistory(){
  const aadhaar = getSession().profile?.aadhaar || window.helmo_profile?.aadhaar;
  if(!aadhaar){
    alert("Please log in to download violations");
    return;
  }
  
  const btn = document.getElementById('downloadViolationsBtn');
  const status = document.getElementById('downloadStatus');
  
  if(btn) btn.disabled = true;
  if(btn) btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Downloading...';
  const from = document.getElementById('downloadFrom')?.value;
  const to = document.getElementById('downloadTo')?.value;
  let downloadUrl = `http://127.0.0.1:5000/api/violations/${encodeURIComponent(aadhaar)}/download`;
  const params = new URLSearchParams();
  if(from) params.set('from', from);
  if(to) params.set('to', to);
  if(Array.from(params).length) downloadUrl += `?${params.toString()}`;

  fetch(downloadUrl)
    .then(res => {
      if(!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.blob();
    })
    .then(blob => {
      // Create temporary download link
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const dateTag = (from || to) ? `_${from||''}-${to||''}` : `_${new Date().toISOString().split('T')[0]}`;
      a.download = `violations_${aadhaar}${dateTag}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      
      // Show success message
      if(btn) btn.disabled = false;
      if(btn) btn.innerHTML = '<i class="fa-solid fa-download"></i> Download as CSV';
      if(status) {
        status.style.display = 'block';
        setTimeout(() => {
          if(status) status.style.display = 'none';
        }, 3000);
      }
      console.log('✅ Violations downloaded');
    })
    .catch(err => {
      console.error('Download error:', err);
      if(btn) {
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-exclamation-circle"></i> Download Failed';
        btn.style.background = '#f87171';
      }
      setTimeout(() => {
        if(btn) {
          btn.innerHTML = '<i class="fa-solid fa-download"></i> Download as CSV';
          btn.style.background = '';
        }
      }, 3000);
    });
}
