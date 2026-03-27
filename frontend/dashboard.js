const token = localStorage.getItem("po_token");
const message = document.getElementById("dashboardMessage");
const API_BASE =
    localStorage.getItem("po_api_base") ||
    (window.location.origin && window.location.origin.startsWith("http")
        ? window.location.origin
        : "http://127.0.0.1:8000");

if (!token) {
    window.location.href = "./login.html";
}

document.getElementById("logoutBtn").addEventListener("click", () => {
    localStorage.removeItem("po_token");
    window.location.href = "./login.html";
});

async function fetchJson(path) {
    const res = await fetch(`${API_BASE}${path}`, {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });
    const raw = await res.text();
    let data = null;
    if (raw) {
        try {
            data = JSON.parse(raw);
        } catch (_err) {
            data = { detail: raw };
        }
    }
    if (!res.ok) {
        throw new Error(data?.detail || `Request failed (HTTP ${res.status})`);
    }
    return data ?? [];
}

async function loadDashboard() {
    try {
        const [purchaseOrders, vendors] = await Promise.all([
            fetchJson("/purchase-orders"),
            fetchJson("/vendors")
        ]);
        const vendorMap = new Map(vendors.map((v) => [v.id, v.name]));
        const tbody = document.getElementById("poTable");
        tbody.innerHTML = "";

        for (const po of purchaseOrders) {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${po.id}</td>
                <td>${po.reference_no}</td>
                <td>${vendorMap.get(po.vendor_id) || po.vendor_id}</td>
                <td><span class="badge bg-secondary">${po.status}</span></td>
                <td>${Number(po.total_amount).toFixed(2)}</td>
                <td>${po.items.length}</td>
            `;
            tbody.appendChild(tr);
        }
    } catch (err) {
        message.className = "alert alert-danger mt-3";
        message.textContent = err.message;
    }
}

loadDashboard();
