document.addEventListener("DOMContentLoaded", () => {
  protect("officer");
  const session = getSession();
  let profile = session.profile || {};

  // ===== Header profile text =====
  const nameEls = qsa("[data-name]");
  const subEls = qsa("[data-sub]");
  function applyHeaderProfile(){
    nameEls.forEach(el => el.textContent = profile.name || "Officer");
    subEls.forEach(el => el.textContent = `Officer ID • ${profile.officerId || "—"}`);
  }
  applyHeaderProfile();

  // ===== Officer profile photo (frontend-only) =====
  const photoKey = `helmo_officer_photo_${(profile.officerId || "default")}`;
  const avatarEls = qsa("[data-officer-avatar]");
  function applyOfficerPhoto(dataUrl){
    const fallback = "assets/images/traffic-officer.png";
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
    applyOfficerPhoto(savedPhoto);
  } else {
    applyOfficerPhoto("");
  }
  const photoInput = qs("#officerPhotoInput");
  if(photoInput){
    photoInput.addEventListener("change", () => {
      const file = photoInput.files && photoInput.files[0];
      if(!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const dataUrl = String(reader.result || "");
        localStorage.setItem(photoKey, dataUrl);
        applyOfficerPhoto(dataUrl);
      };
      reader.readAsDataURL(file);
    });
  }

  const ofEmailView = qs("#of_email_view");
  if(ofEmailView) ofEmailView.textContent = profile.email || "—";

  // ===== Officer profile form (new) =====
  const officerProfileForm = qs("#officerProfileForm");
  const opResetBtn = qs("#op_reset");
  function fillOfficerProfileForm(){
    if(!officerProfileForm) return;
    const f = (id)=>qs(id);
    f("#op_name").value = profile.name || "";
    f("#op_id").value = profile.officerId || "";
    f("#op_email").value = profile.email || "";
    f("#op_dept").value = profile.dept || "Traffic Police";
  }
  fillOfficerProfileForm();

  if(officerProfileForm){
    officerProfileForm.addEventListener("submit", (e)=>{
      e.preventDefault();
      profile = {
        ...profile,
        name: qs("#op_name").value.trim() || "Officer",
        officerId: qs("#op_id").value.trim() || profile.officerId || "",
        email: qs("#op_email").value.trim() || "",
        dept: qs("#op_dept").value.trim() || "Traffic Police",
      };
      saveSession("officer", profile);
      applyHeaderProfile();
      if(ofEmailView) ofEmailView.textContent = profile.email || "—";
      alert("Profile saved (frontend demo).");
    });
  }
  if(opResetBtn){
    opResetBtn.addEventListener("click", ()=>{
      fillOfficerProfileForm();
    });
  }

  // ===== Navigation =====
  const navLinks = qsa(".nav a[data-section]");
  const sections = qsa(".section");

  function activate(id){
    navLinks.forEach(a => a.classList.toggle("active", a.getAttribute("data-section")===id));
    sections.forEach(s => s.classList.toggle("active", s.id===id));
    const title = qs("[data-page-title]");
    const desc = qs("[data-page-desc]");
    const meta = {
      home: ["Home", "Monitor detections, review summaries and take quick actions."],
      profile: ["Profile", "Manage officer biodata and profile photo."],
      today: ["Today’s Detection", "Upload surveillance video and review detected violations."],
      month: ["Monthly Detection", "Monthly summaries, trends and zone-wise statistics (demo)."],
      year: ["Yearly Detection", "Yearly performance, compliance trends and insights (demo)."],
      reports: ["Reports", "Generate filtered reports for internal use (UI only)."],
      settings: ["Settings", "Manage officer preferences and security (demo)."]
    };
    if(meta[id]){
      title.textContent = meta[id][0];
      desc.textContent = meta[id][1];
    }
  }
  navLinks.forEach(a => a.addEventListener("click", (e)=>{ e.preventDefault(); activate(a.getAttribute("data-section")); }));
  activate("home");

  // ===== KPIs placeholders =====
  const kpiUploads = qs("[data-kpi-uploads]");
  const kpiHelmet = qs("[data-kpi-helmet]");
  const kpiPlates = qs("[data-kpi-plates]");
  const kpiPending = qs("[data-kpi-pending]");
  
  if(kpiUploads) kpiUploads.textContent = "0";
  if(kpiHelmet) kpiHelmet.textContent = "0";
  if(kpiPlates) kpiPlates.textContent = "0";
  if(kpiPending) kpiPending.textContent = "0";

  // ===== Today's detection - Backend API =====
  const uploadForm = qs("#uploadForm");
  const summaryBox = qs("#summaryBox");
  const videoPlayerContainer = qs("#videoPlayerContainer");
  const detectionVideo = qs("#detectionVideo");
  const detectedVideoContainer = qs("#detectedVideoContainer");
  const detectedOutputVideo = qs("#detectedOutputVideo");
  const noVideoMessage = qs("#noVideoMessage");
  const noDetectedVideoMessage = qs("#noDetectedVideoMessage");
  let detections = [];
  let uploadedVideoUrl = null;
  // Ensure video element allows cross-origin requests for backend-served video
  try{
    if(detectionVideo) detectionVideo.crossOrigin = 'anonymous';
    if(detectedOutputVideo) detectedOutputVideo.crossOrigin = 'anonymous';
    
    // Add event listeners for debugging
    if(detectedOutputVideo){
      detectedOutputVideo.addEventListener('loadstart', () => console.log('📹 Detected video: loadstart event'));
      detectedOutputVideo.addEventListener('canplay', () => console.log('📹 Detected video: canplay event - video is ready!'));
      detectedOutputVideo.addEventListener('error', (e) => console.error('❌ Detected video: error event', e));
    }
  }catch(e){ console.warn('Could not set crossOrigin on video element', e); }

  function renderDetections(){
    // Only update detection results panel on the right
    console.log("🔄 renderDetections() called");
    console.log("summaryBox element:", summaryBox);
    console.log("detections array:", detections);
    
    if(!summaryBox) {
      console.error("❌ summaryBox element not found!");
      return;
    }

    const helmet = detections.filter(x=>x.violation && x.violation.toLowerCase().includes("helmet")).length;
    const totalCases = detections.length;
    const pending = detections.filter(x=>x.status==="Pending").length;
    
    console.log("Stats - Total:", totalCases, "Helmet:", helmet, "Pending:", pending);

    if(kpiUploads) kpiUploads.textContent = totalCases ? "1" : "0";
    if(kpiHelmet) kpiHelmet.textContent = String(helmet);
    if(kpiPlates) kpiPlates.textContent = String(totalCases);
    if(kpiPending) kpiPending.textContent = String(pending);

    if(summaryBox){
      const detailsHtml = detections.length ? detections.map((d, idx)=>{
        console.log(`Building card for detection ${idx + 1}:`, d);
        return `
        <div style="padding:1.5rem; background:rgba(30,136,229,.12); border:2px solid rgba(30,136,229,.3); border-radius:12px; margin-bottom:1.5rem">
          <!-- Thumbnail Image -->
          ${d.thumbnail_url ? `<div style="text-align:center; margin-bottom:1.2rem">
            <img src="${d.thumbnail_url}" alt="Detection" style="max-width:100%; height:auto; border-radius:8px; max-height:200px; border:2px solid rgba(30,136,229,.5)">
          </div>` : ''}
          
          <!-- Fine Amount - Top Priority -->
          <div style="background:linear-gradient(135deg, rgba(248,113,113,.25) 0%, rgba(251,191,36,.15) 100%); border:2px solid rgba(248,113,113,.5); border-radius:8px; padding:1rem; text-align:center; margin-bottom:1.2rem">
            <div style="font-size:0.75rem; color:rgba(255,255,255,.7); text-transform:uppercase; font-weight:600; margin-bottom:0.4rem">💰 Fine Amount</div>
            <div style="font-size:2rem; font-weight:900; color:#f87171">₹ ${d.amount || 100}</div>
            <div style="font-size:0.9rem; color:rgba(248,113,113,.9); margin-top:0.5rem">${d.name || "Unknown"} - No Helmet Detected</div>
          </div>
          
          <!-- Details Grid -->
          <div style="display:grid; grid-template-columns:1fr; gap:0.8rem; font-size:0.95rem">
            <div style="border-left:4px solid #4ade80; padding-left:1rem">
              <label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">📍 License Plate</label>
              <div style="font-weight:900; font-size:1.5rem; color:#4ade80; letter-spacing:2px; font-family:monospace; margin-top:0.3rem">${d.plate || "N/A"}</div>
            </div>
            <div>
              <label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">👤 Rider Name</label>
              <div style="font-weight:700; font-size:1.1rem; margin-top:0.3rem">${d.name || "Unknown"}</div>
            </div>
            <div>
              <label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">🪖 Helmet Status</label>
              <div style="font-weight:900; font-size:1rem; color:${d.helmet ? '#4ade80' : '#f87171'}; display:flex; align-items:center; gap:.5rem; margin-top:0.3rem">
                <i class="fa-solid ${d.helmet ? 'fa-check-circle' : 'fa-circle-xmark'}" style="font-size:1.1rem"></i>
                <span>${d.helmet ? 'DETECTED ✓' : 'NOT DETECTED ✗'}</span>
              </div>
            </div>
            <div>
              <label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">🆔 Aadhaar Number</label>
              <div style="font-weight:700; font-size:0.95rem; font-family:monospace; margin-top:0.3rem">${d.aadhar || "N/A"}</div>
            </div>
            <div>
              <label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">📍 Address</label>
              <div style="font-weight:700; font-size:0.9rem; line-height:1.5; margin-top:0.3rem">${d.address || "N/A"}</div>
            </div>
            ${d.phone ? `<div><label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">☎️ Phone</label><div style="font-weight:700; font-size:0.9rem; margin-top:0.3rem">${d.phone}</div></div>` : ''}
            ${d.vehicle_type ? `<div><label style="color:rgba(255,255,255,.6); font-weight:600; font-size:0.75rem; text-transform:uppercase">🚗 Vehicle Type</label><div style="font-weight:700; font-size:0.9rem; margin-top:0.3rem">${d.vehicle_type}</div></div>` : ''}
          </div>
          
          <!-- Status -->
          <div style="background:linear-gradient(90deg, rgba(74,222,128,.15) 0%, rgba(30,136,229,.1) 100%); border-left:4px solid #4ade80; border-radius:8px; padding:0.8rem 1rem; text-align:center; margin-top:0.8rem">
            <div style="color:#4ade80; font-weight:700; font-size:0.9rem">
              <i class="fa-solid fa-check-circle" style="margin-right:.4rem"></i>
              Violation Detected
            </div>
          </div>
        </div>
      `;
      }).join("") : `<div style="padding:2.5rem 1.5rem; text-align:center; color:rgba(255,255,255,.5)">
        <i class="fa-solid fa-circle-check" style="font-size:3rem; display:block; margin-bottom:1rem; opacity:0.3"></i>
        <p style="font-weight:600; margin:0.5rem 0; font-size:1.025rem"><strong>Ready to Detect Violations</strong></p>
        <p style="font-size:0.9rem; margin:0; color:rgba(255,255,255,.45)">Upload a video above to start detection and view violation details</p>
      </div>`;

      summaryBox.innerHTML = `
        <div class="card glass" style="margin-top:0">
          <h3 style="margin:0 0 1.2rem; display:flex; align-items:center; gap:.6rem">
            <i class="fa-solid ${detections.length ? 'fa-check-circle' : 'fa-hourglass-start'}" style="color:${detections.length ? '#4ade80' : 'rgba(30,136,229,.6)'}"></i>
            Detection Results ${detections.length ? `(${detections.length})` : ''}
          </h3>
          ${detailsHtml}
        </div>
      `;
      
      console.log("✅ renderDetections - HTML updated in summaryBox");
      console.log("📍 summaryBox content:", summaryBox.innerHTML.substring(0, 100) + "...");
      console.log("🔍 summaryBox element visible:", summaryBox.offsetParent !== null ? "YES" : "NO");
    }
  }

  // (Removed demo detection generator - now using real backend detections)

  if(uploadForm){
    uploadForm.addEventListener("submit",(e)=>{
      e.preventDefault();
      const file = qs("#videoFile").files[0];
      if(!file){
        return alert("Please choose a video file.");
      }
      
      console.log("📹 Selected video:", file.name, "Size:", Math.round(file.size/1024/1024, 2), "MB");
      
      // Create a local video preview URL
      if(uploadedVideoUrl){
        try{ URL.revokeObjectURL(uploadedVideoUrl); }catch(e){}
      }
      uploadedVideoUrl = URL.createObjectURL(file);
      
      // Display video player
      if(detectionVideo && videoPlayerContainer){
        detectionVideo.src = uploadedVideoUrl;
        videoPlayerContainer.style.display = 'block';
        if(noVideoMessage) noVideoMessage.style.display = 'none';
        console.log("✅ Video loaded in player");
      } else {
        console.warn("⚠️ Video player elements not found");
      }
      
      // Show loading state
      const submitBtn = uploadForm.querySelector("button[type='submit']");
      const originalText = submitBtn.innerHTML;
      submitBtn.disabled = true;
      submitBtn.innerHTML = "<i class='fa-solid fa-spinner'></i> Processing...";
      
      // Show loading message
      const successMsg = qs("#uploadForm .mini");
      if(successMsg){
        successMsg.innerHTML = `<span style="color:#fbbf24"><i class="fa-solid fa-hourglass-end"></i> Uploading and processing... This may take 30-120 seconds depending on video length.</span>`;
      }
      
      // Create FormData and POST to backend
      const formData = new FormData();
      formData.append("video", file);
      
      console.log("📤 Uploading video to backend...", file.name);
      fetch("http://127.0.0.1:5000/api/detect-video", {
        method: "POST",
        body: formData
        
      })
      .then(res => {
        console.log("Response status:", res.status);
        if(!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then(data => {
        console.log("✅ Backend response:", data);
        console.log("📋 Full JSON response:", JSON.stringify(data, null, 2));
        console.log("Detections field exists?", "detections" in data);
        console.log("Detections array:", data.detections);
        console.log("Detections count:", data.detections ? data.detections.length : "UNDEFINED OR NULL");
        console.log("detection_count field:", data.detection_count);
        console.log("status field:", data.status);
        
        if(data.error){
          console.error("Backend error:", data.error);
          alert("Detection error: " + data.error);
          if(successMsg) successMsg.innerHTML = `<span style="color:#f87171"><i class="fa-solid fa-circle-xmark"></i> Error: ${data.error}</span>`;
        } else {
          // Update detections from backend response
          detections = data.detections || [];
          // Show raw backend JSON for debugging (creates element if missing)
          try{
            let dump = qs('#apiResponseDump');
            if(!dump){
              dump = document.createElement('pre');
              dump.id = 'apiResponseDump';
              dump.style.maxHeight = '10rem';
              dump.style.overflow = 'auto';
              dump.style.background = 'rgba(0,0,0,.35)';
              dump.style.padding = '.6rem';
              dump.style.marginTop = '.6rem';
              dump.style.borderRadius = '8px';
              const parent = uploadForm || document.body;
              parent.appendChild(dump);
            }
            dump.textContent = JSON.stringify(data, null, 2);
          }catch(e){ console.warn('Could not show apiResponseDump', e); }
          console.log(`📊 Received ${detections.length} detections`);
          console.log("Detections object:", detections);
          
          // Show UPLOADED VIDEO on the left
          console.log("🎥 Showing uploaded video on left side");
          if(uploadedVideoUrl){
            if(detectionVideo){
              detectionVideo.src = uploadedVideoUrl;
              videoPlayerContainer.style.display = 'block';
              if(noVideoMessage) noVideoMessage.style.display = 'none';
              console.log("✅ Uploaded video ready");
            }
          }
          
          // Show DETECTED/OUTPUT VIDEO on the right
          if(data.annotated_video_url && data.annotated_video_url !== ""){
            console.log("🎬 Backend returned annotated_video_url:", data.annotated_video_url);
            
            if(detectedOutputVideo){
              console.log("📍 Configuring detected video player (fetch-then-play)");

              // Remove any existing source elements
              detectedOutputVideo.innerHTML = '';

              // Preferred flow: fetch the video as a blob first, then assign object URL
              const annotatedUrl = data.annotated_video_url;
              detectedVideoContainer.style.display = 'block';
              if(noDetectedVideoMessage) noDetectedVideoMessage.style.display = 'none';

              // Preferred flow: fetch the video as a blob first, then assign object URL
              // This avoids some browser codec/streaming issues where direct src fails.
              (async function(){
                let currentBlobUrl = null;
                try{
                  const r = await fetch(annotatedUrl);
                  if(!r.ok) throw new Error('HTTP ' + r.status);
                  console.log('Fetched video headers:', r.headers.get('Content-Type'), r.headers.get('Content-Length'));
                  const blob = await r.blob();

                  // create object URL and assign
                  currentBlobUrl = URL.createObjectURL(blob);
                  detectedOutputVideo.preload = 'auto';
                  detectedOutputVideo.src = currentBlobUrl;
                  detectedOutputVideo.load();

                  // metadata / canplay handlers for debug
                  detectedOutputVideo.onloadedmetadata = function(){ console.log('✅ loadedmetadata (blob) duration=' + this.duration); };
                  detectedOutputVideo.oncanplay = function(){ console.log('✅ canplay (blob) - ready'); };

                  // Add robust error handler: if blob URL fails to play, try rewrapping blob with a guessed mime-type (mp4)
                  const onErrorOnce = (ev) => {
                    console.error('❌ video error on blob URL', ev, detectedOutputVideo.error);
                    try{
                      // Attempt to coerce the blob to MP4 container type (may help some browsers)
                      const coerced = blob.slice(0, blob.size, 'video/mp4');
                      const altUrl = URL.createObjectURL(coerced);
                      console.log('Attempting second try with coerced video/mp4 blob');
                      // cleanup previous blob URL
                      try{ if(currentBlobUrl) URL.revokeObjectURL(currentBlobUrl); }catch(e){}
                      currentBlobUrl = altUrl;
                      detectedOutputVideo.src = altUrl;
                      detectedOutputVideo.load();
                      detectedOutputVideo.play().catch(e=>console.log('Autoplay prevented after coercion:', e));
                    }catch(err){
                      console.error('Coercion fallback failed:', err);
                      // last resort: set direct src to annotated URL
                      try{ detectedOutputVideo.src = annotatedUrl; detectedOutputVideo.load(); }catch(e){ console.error('Direct src fallback also failed', e); }
                    }
                    // remove this handler after first invocation
                    detectedOutputVideo.removeEventListener('error', onErrorOnce);
                  };
                  detectedOutputVideo.addEventListener('error', onErrorOnce);

                  // try autoplay (some browsers block autoplay with sound)
                  detectedOutputVideo.play().catch(e => console.log('Autoplay prevented:', e));
                  console.log('✅ Blob assigned to video element');

                  // revoke blob URL after a minute to avoid leaking memory (but only if still not in use)
                  setTimeout(()=>{
                    try{
                      if(currentBlobUrl){
                        URL.revokeObjectURL(currentBlobUrl);
                        console.log('Revoked old blob URL to free memory');
                      }
                    }catch(e){ }
                  }, 60_000);

                }catch(err){
                  console.error('Fetch-then-play failed, falling back to direct src:', err);
                  try{ detectedOutputVideo.src = annotatedUrl; detectedOutputVideo.load(); }catch(e){ console.error('Direct src fallback also failed', e); }
                }
              })();

            } else {
              console.error("❌ detectedOutputVideo element not found!");
            }
          } else {
            console.warn("⚠️  No annotated_video_url in response");
          }
          
          // Call renderDetections to display results
          console.log("Calling renderDetections...");
          renderDetections();
          console.log("After renderDetections call");
          // Show processed fine messages and overlay first detection on video
          try{
            const first = detections && detections[0];
            if(detections.length > 0){
              // Show a concise notification about fines processed
              if(successMsg) successMsg.innerHTML = `<span style="color:#4ade80"><i class="fa-solid fa-check-double"></i> ✅ Detection completed! ${detections.length} violation(s) detected. Fines processed.</span>`;

              // Show individual citizen messages briefly
              detections.forEach(d=>{
                const msg = `Fine processed for ${d.name || d.plate}: ₹${d.amount}`;
                console.log(msg);
              });

              // NOTE: Overlay is no longer shown on input video
              // The detected video already has marks embedded in the video itself
              // (boxes, helmet status, plate number drawn on frames)
            } else {
              if(successMsg) successMsg.innerHTML = `<span style="color:#60a5fa"><i class="fa-solid fa-circle-check"></i> Detection completed. No violations detected in this video.</span>`;
            }
          }catch(e){ console.error('Error showing fines/overlay', e); }
          // Display success message
          if(detections.length > 0){
            if(successMsg) successMsg.innerHTML = `<span style="color:#4ade80"><i class="fa-solid fa-check-double"></i> ✅ Detection completed! ${detections.length} violation(s) detected. See details below.</span>`;
          } else {
            if(successMsg) successMsg.innerHTML = `<span style="color:#60a5fa"><i class="fa-solid fa-circle-check"></i> Detection completed. No violations detected in this video.</span>`;
          }
        }
      })
      .catch(err => {
        console.error("❌ Upload error:", err);
        if(successMsg) successMsg.innerHTML = `<span style="color:#f87171"><i class="fa-solid fa-triangle-exclamation"></i> Connection error: ${err.message}</span>`;
        alert("❌ Backend Connection Error\n\nMake sure:\n1. Backend is running: python server.py\n2. MongoDB is running\n3. Video is in MP4 format\n4. Check browser console for details\n\nError: " + err.message);
      })
      .finally(() => {
        console.log("✅ Upload complete - STAYING on Today's Detection page");
        // IMPORTANT: Keep the "today" section visible after upload
        activate("today");
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
      });
    });
  }
  renderDetections();

  // (Removed monthly/yearly demo data generators)

  // ===== Logout =====
  const logout = qs("[data-logout]");
  if(logout){
    logout.addEventListener("click", ()=>{
      clearSession();
      window.location.replace("login-select.html");
    });
  }
});
