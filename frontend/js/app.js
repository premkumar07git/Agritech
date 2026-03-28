/* ═══════════════════════════════════════════════════════════════════
   AgriTech AI Platform - Client-side JavaScript
   ═══════════════════════════════════════════════════════════════════ */

const API_BASE = window.location.origin;
const PREDICTIONS_KEY = 'agritech_predictions';

// ─── Prediction Storage ────────────────────────────────────────────
function loadPredictions() {
    const stored = localStorage.getItem(PREDICTIONS_KEY);
    return stored ? JSON.parse(stored) : {
        crop_yield: null,
        crop_recommendation: null,
        soil_classification: null,
        disease_detection: null,
        pest_detection: null
    };
}

function savePrediction(type, data) {
    const predictions = loadPredictions();
    predictions[type] = data;
    localStorage.setItem(PREDICTIONS_KEY, JSON.stringify(predictions));
}

function clearPredictions() {
    localStorage.removeItem(PREDICTIONS_KEY);
}

function goToResults() {
    window.location.href = '/results';
}

// ─── Token helpers ─────────────────────────────────────────────────
function getToken() {
    return localStorage.getItem("agritech_token");
}

function setToken(token, username) {
    localStorage.setItem("agritech_token", token);
    localStorage.setItem("agritech_user", username);
}

function clearToken() {
    localStorage.removeItem("agritech_token");
    localStorage.removeItem("agritech_user");
}

function authHeaders() {
    return {
        Authorization: "Bearer " + getToken(),
        "Content-Type": "application/json",
    };
}

function requireAuth() {
    if (!getToken()) {
        window.location.href = "/login";
    }
}

// ─── Alert helpers ─────────────────────────────────────────────────
function showAlert(id, message, type) {
    const el = document.getElementById(id);
    if (!el) return;
    el.className = "alert alert-" + type;
    el.textContent = message;
    el.style.display = "block";
    setTimeout(() => { el.style.display = "none"; }, 5000);
}

// ─── Signup ────────────────────────────────────────────────────────
async function handleSignup(e) {
    e.preventDefault();
    const btn = e.target.querySelector("button");
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Creating account...';

    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
        const res = await fetch(API_BASE + "/api/signup", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, email, password }),
        });
        const data = await res.json();

        if (res.ok) {
            showAlert("alert-box", "Account created! Redirecting to login...", "success");
            setTimeout(() => { window.location.href = "/login"; }, 1500);
        } else {
            showAlert("alert-box", data.detail || "Signup failed", "error");
        }
    } catch (err) {
        showAlert("alert-box", "Network error. Please try again.", "error");
    }
    btn.disabled = false;
    btn.textContent = "Create Account";
}

// ─── Login ─────────────────────────────────────────────────────────
async function handleLogin(e) {
    e.preventDefault();
    const btn = e.target.querySelector("button");
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Signing in...';

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    try {
        const res = await fetch(API_BASE + "/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password }),
        });
        const data = await res.json();

        if (res.ok) {
            setToken(data.access_token, data.username);
            window.location.href = "/dashboard";
        } else {
            showAlert("alert-box", data.detail || "Login failed", "error");
        }
    } catch (err) {
        showAlert("alert-box", "Network error. Please try again.", "error");
    }
    btn.disabled = false;
    btn.textContent = "Sign In";
}

// ─── Logout ────────────────────────────────────────────────────────
function logout() {
    clearToken();
    window.location.href = "/";
}

// ─── Sidebar navigation ───────────────────────────────────────────
function showSection(sectionId) {
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));

    const section = document.getElementById(sectionId);
    if (section) section.classList.add("active");

    const navItem = document.querySelector(`[data-section="${sectionId}"]`);
    if (navItem) navItem.classList.add("active");
}

// ─── Load dropdown options on dashboard init ───────────────────────
async function loadDashboardOptions() {
    try {
        // Load crop yield dropdown options
        const yieldRes = await fetch(API_BASE + "/api/predict/crop-yield/options", {
            headers: authHeaders(),
        });
        if (yieldRes.ok) {
            const yieldData = await yieldRes.json();
            const opts = yieldData.options;
            populateSelect("yield-crop", opts.Crop || []);
            populateSelect("yield-season", opts.Season || []);
            populateSelect("yield-state", opts.State || []);
        }

        // Load NPK dropdown options
        const npkRes = await fetch(API_BASE + "/api/predict/crop/options", {
            headers: authHeaders(),
        });
        if (npkRes.ok) {
            const npkData = await npkRes.json();
            const opts = npkData.options;
            populateSelect("npk-soil-type", opts.soil_types || []);
            populateSelect("npk-variety", opts.varieties || []);
        }
    } catch (err) {
        console.error("Failed to load options:", err);
    }
}

function populateSelect(id, values) {
    const sel = document.getElementById(id);
    if (!sel) return;
    // Keep the first placeholder option
    while (sel.options.length > 1) sel.remove(1);
    values.forEach(v => {
        const opt = document.createElement("option");
        opt.value = v;
        opt.textContent = v;
        sel.appendChild(opt);
    });
}

// ─── Crop Yield Prediction ─────────────────────────────────────────
async function predictCropYield(e) {
    e.preventDefault();
    const btn = document.getElementById("btn-yield");
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Predicting...';

    const payload = {
        crop: document.getElementById("yield-crop").value,
        crop_year: parseInt(document.getElementById("yield-year").value),
        season: document.getElementById("yield-season").value,
        state: document.getElementById("yield-state").value,
        area: parseFloat(document.getElementById("yield-area").value),
        annual_rainfall: parseFloat(document.getElementById("yield-rainfall").value),
        fertilizer: parseFloat(document.getElementById("yield-fertilizer").value),
        pesticide: parseFloat(document.getElementById("yield-pesticide").value),
        avg_temperature: parseFloat(document.getElementById("yield-avg-temp").value),
        max_temperature: parseFloat(document.getElementById("yield-max-temp").value),
        min_temperature: parseFloat(document.getElementById("yield-min-temp").value),
    };

    try {
        const res = await fetch(API_BASE + "/api/predict/crop-yield", {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        showResult("result-yield", data);

        // Save prediction for chatbot context
        if (data.success) {
            savePrediction('crop_yield', {
                ...data,
                crop: payload.crop,
                season: payload.season,
                state: payload.state,
                area: payload.area,
                fertilizer: payload.fertilizer,
                pesticide: payload.pesticide
            });
            showToast('Crop yield prediction saved! Ask AgriBot for advice.', 'success');
        }
    } catch (err) {
        showResult("result-yield", { success: false, prediction: "Network error" });
    }
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-calculator"></i> Predict Yield';
}

// ─── Crop Recommendation (NPK) ────────────────────────────────────
async function predictCrop(e) {
    e.preventDefault();
    const btn = document.getElementById("btn-npk");
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Predicting...';

    const payload = {
        nitrogen: parseFloat(document.getElementById("npk-nitrogen").value),
        phosphorus: parseFloat(document.getElementById("npk-phosphorus").value),
        potassium: parseFloat(document.getElementById("npk-potassium").value),
        temperature: parseFloat(document.getElementById("npk-temperature").value),
        humidity: parseFloat(document.getElementById("npk-humidity").value),
        ph_value: parseFloat(document.getElementById("npk-ph").value),
        rainfall: parseFloat(document.getElementById("npk-rainfall").value),
        soil_type: document.getElementById("npk-soil-type").value,
        variety: document.getElementById("npk-variety").value,
    };

    try {
        const res = await fetch(API_BASE + "/api/predict/crop", {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        showResult("result-npk", data);

        // Save prediction for chatbot context
        if (data.success) {
            savePrediction('crop_recommendation', {
                ...data,
                nitrogen: payload.nitrogen,
                phosphorus: payload.phosphorus,
                potassium: payload.potassium,
                temperature: payload.temperature,
                humidity: payload.humidity,
                ph_value: payload.ph_value,
                rainfall: payload.rainfall,
                soil_type: payload.soil_type
            });
            showToast('Crop recommendation saved! Ask AgriBot for advice.', 'success');
        }
    } catch (err) {
        showResult("result-npk", { success: false, prediction: "Network error" });
    }
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-search"></i> Recommend Crop';
}

// ─── Image upload predictions (soil, disease, pest) ────────────────
async function predictImage(endpoint, fileInputId, resultId, btnId) {
    const btn = document.getElementById(btnId);
    const fileInput = document.getElementById(fileInputId);
    if (!fileInput.files.length) {
        alert("Please select an image file first.");
        return;
    }

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Analyzing...';

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        const res = await fetch(API_BASE + "/api/predict/" + endpoint, {
            method: "POST",
            headers: { Authorization: "Bearer " + getToken() },
            body: formData,
        });
        const data = await res.json();

        if (endpoint === "pest") {
            showPestResult(resultId, data);
            // Save pest detection for chatbot context
            if (data.success) {
                savePrediction('pest_detection', {
                    prediction: data.prediction,
                    total_detections: data.details?.total_detections || 0,
                    detections: data.details?.detections || []
                });
                showToast('Pest detection saved! Ask AgriBot for control methods.', 'success');
            }
        } else {
            showResult(resultId, data);
            // Save soil or disease detection for chatbot context
            if (data.success) {
                if (endpoint === "soil") {
                    savePrediction('soil_classification', {
                        prediction: data.prediction,
                        confidence: data.confidence
                    });
                    showToast('Soil classification saved! Ask AgriBot about your soil.', 'success');
                } else if (endpoint === "disease") {
                    savePrediction('disease_detection', {
                        prediction: data.prediction,
                        confidence: data.confidence
                    });
                    showToast('Disease detection saved! Ask AgriBot for treatment.', 'success');
                }
            }
        }
    } catch (err) {
        showResult(resultId, { success: false, prediction: "Network error" });
    }
    btn.disabled = false;
    btn.innerHTML = `<i class="fas fa-${endpoint === 'soil' ? 'microscope' : endpoint === 'disease' ? 'stethoscope' : 'search'}"></i> ${btn.getAttribute("data-label") || "Analyze"}`;
}

// ─── Display results ───────────────────────────────────────────────
function showResult(panelId, data) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    panel.classList.add("visible");

    const valueEl = panel.querySelector(".result-value");
    const detailsEl = panel.querySelector(".result-details");

    if (data.success) {
        valueEl.textContent = data.prediction;
        let detailsHTML = "";
        if (data.confidence) {
            detailsHTML += `<div>Confidence: <span>${data.confidence}%</span></div>`;
        }
        if (data.details) {
            Object.entries(data.details).forEach(([key, val]) => {
                if (key === "all_probabilities") {
                    detailsHTML += `<div style="margin-top:8px;"><strong>All Probabilities:</strong></div>`;
                    Object.entries(val).forEach(([cls, prob]) => {
                        detailsHTML += `<div>&nbsp;&nbsp;${cls}: <span>${prob}%</span></div>`;
                    });
                } else if (key !== "detections") {
                    detailsHTML += `<div>${formatKey(key)}: <span>${val}</span></div>`;
                }
            });
        }
        detailsEl.innerHTML = detailsHTML;
    } else {
        valueEl.textContent = "Error";
        detailsEl.textContent = data.prediction || data.detail || "Prediction failed";
    }
}

function showPestResult(panelId, data) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    panel.classList.add("visible");

    const valueEl = panel.querySelector(".result-value");
    const detailsEl = panel.querySelector(".result-details");

    if (data.success) {
        valueEl.textContent = data.prediction;
        let html = `<div>Total Detections: <span>${data.details.total_detections}</span></div>`;
        if (data.details.detections && data.details.detections.length) {
            html += `<ul class="detection-list">`;
            data.details.detections.forEach(d => {
                html += `<li><span class="pest-name">${d.pest}</span>
                         <span class="pest-conf">${d.confidence}%</span></li>`;
            });
            html += `</ul>`;
        }
        detailsEl.innerHTML = html;
    } else {
        valueEl.textContent = "Error";
        detailsEl.textContent = data.prediction || "Detection failed";
    }
}

function formatKey(key) {
    return key.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
}

// ─── File upload UI ────────────────────────────────────────────────
function setupFileUpload(dropzoneId, fileInputId) {
    const dropzone = document.getElementById(dropzoneId);
    const fileInput = document.getElementById(fileInputId);
    if (!dropzone || !fileInput) return;

    dropzone.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", () => {
        const nameEl = dropzone.querySelector(".file-name");
        if (fileInput.files.length) {
            nameEl.textContent = fileInput.files[0].name;
        } else {
            nameEl.textContent = "";
        }
    });

    // Drag and drop support
    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("drag-over");
    });

    dropzone.addEventListener("dragleave", (e) => {
        e.preventDefault();
        dropzone.classList.remove("drag-over");
    });

    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("drag-over");
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            const nameEl = dropzone.querySelector(".file-name");
            nameEl.textContent = e.dataTransfer.files[0].name;

            // Trigger change event for preview
            const event = new Event("change", { bubbles: true });
            fileInput.dispatchEvent(event);
        }
    });
}

// ─── Notification Toast ────────────────────────────────────────────
function showToast(message, type = "info") {
    // Remove existing toast
    const existing = document.querySelector(".toast");
    if (existing) existing.remove();

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;

    document.body.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.classList.add("fade-out");
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Add toast styles dynamically
const toastStyle = document.createElement("style");
toastStyle.textContent = `
    .toast {
        position: fixed;
        bottom: 24px;
        right: 24px;
        padding: 16px 24px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 14px;
        z-index: 9999;
        animation: slideIn 0.3s ease;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    .toast-success {
        background: rgba(67, 160, 71, 0.95);
        color: white;
    }
    .toast-error {
        background: rgba(229, 57, 53, 0.95);
        color: white;
    }
    .toast-info {
        background: rgba(33, 150, 243, 0.95);
        color: white;
    }
    .toast.fade-out {
        animation: slideOut 0.3s ease forwards;
    }
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(toastStyle);
