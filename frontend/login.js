const form = document.getElementById("loginForm");
const msg = document.getElementById("message");
const tempLoginBtn = document.getElementById("tempLoginBtn");

function getCandidateApiBases() {
    const saved = localStorage.getItem("po_api_base");
    const origin = window.location.origin && window.location.origin.startsWith("http")
        ? window.location.origin
        : null;
    return [saved, origin, "http://127.0.0.1:8000", "http://localhost:8000"].filter(Boolean);
}

async function parseResponse(res) {
    const raw = await res.text();
    if (!raw) return null;
    try {
        return JSON.parse(raw);
    } catch (_err) {
        return { detail: raw };
    }
}

function storeTokenAndRedirect(data) {
    if (!data?.access_token) {
        throw new Error("Login failed: access token missing in response.");
    }
    localStorage.setItem("po_token", data.access_token);
    window.location.href = "./index.html";
}

async function requestWithApiFallback(path, options) {
    let lastError = null;
    for (const base of getCandidateApiBases()) {
        try {
            const res = await fetch(`${base}${path}`, options);
            // If this host responds but does not support the API route/method,
            // try the next candidate backend instead of failing immediately.
            if (res.status === 404 || res.status === 405) {
                continue;
            }
            localStorage.setItem("po_api_base", base);
            return res;
        } catch (err) {
            lastError = err;
        }
    }
    throw new Error(
        `Failed to reach backend API. Start FastAPI with "uvicorn main:app --reload". ${lastError?.message || ""}`.trim()
    );
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    msg.textContent = "";
    msg.className = "";

    const payload = {
        username: document.getElementById("username").value.trim(),
        password: document.getElementById("password").value
    };

    try {
        const res = await requestWithApiFallback("/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await parseResponse(res);
        if (!res.ok) {
            throw new Error(data?.detail || `Login failed (HTTP ${res.status})`);
        }
        storeTokenAndRedirect(data);
    } catch (err) {
        msg.className = "alert alert-danger";
        msg.textContent = err.message;
    }
});

tempLoginBtn.addEventListener("click", async () => {
    msg.textContent = "";
    msg.className = "";
    try {
        const res = await requestWithApiFallback("/auth/temp-login", {
            method: "POST",
            headers: { "Content-Type": "application/json" }
        });
        const data = await parseResponse(res);
        if (!res.ok) {
            throw new Error(data?.detail || `Temporary login failed (HTTP ${res.status})`);
        }
        storeTokenAndRedirect(data);
    } catch (err) {
        msg.className = "alert alert-danger";
        msg.textContent = err.message;
    }
});
