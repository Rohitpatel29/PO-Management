const tokenPo = localStorage.getItem("po_token");
if (!tokenPo) {
    window.location.href = "./login.html";
}

const formMessage = document.getElementById("formMessage");
const itemsTable = document.getElementById("itemsTable");
const vendorSelect = document.getElementById("vendorId");
const addRowBtn = document.getElementById("addRowBtn");
const API_BASE =
    localStorage.getItem("po_api_base") ||
    (window.location.origin && window.location.origin.startsWith("http")
        ? window.location.origin
        : "http://127.0.0.1:8000");

let productsCache = [];

document.getElementById("logoutBtn").addEventListener("click", () => {
    localStorage.removeItem("po_token");
    window.location.href = "./login.html";
});

async function api(path, options = {}) {
    const res = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${tokenPo}`,
            ...(options.headers || {})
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
    if (!res.ok) throw new Error(data?.detail || `API request failed (HTTP ${res.status})`);
    return data;
}

function optionHtml(products) {
    return products
        .map((p) => `<option value="${p.id}">${p.name} (${p.sku})</option>`)
        .join("");
}

function addRow() {
    const tr = document.createElement("tr");
    tr.innerHTML = `
        <td><select class="form-select product-select">${optionHtml(productsCache)}</select></td>
        <td class="unit-price">0.00</td>
        <td class="stock-level">0</td>
        <td><input type="number" class="form-control quantity-input" min="1" value="1" /></td>
        <td class="line-total">0.00</td>
        <td>
            <button type="button" class="btn btn-sm btn-outline-secondary ai-btn">Generate Description</button>
            <div class="small text-muted mt-1 ai-text"></div>
        </td>
        <td><button type="button" class="btn btn-sm btn-danger remove-btn">Remove</button></td>
    `;
    itemsTable.appendChild(tr);
    wireRowEvents(tr);
    recalc();
}

function wireRowEvents(row) {
    row.querySelector(".product-select").addEventListener("change", () => recalc());
    row.querySelector(".quantity-input").addEventListener("input", () => recalc());
    row.querySelector(".remove-btn").addEventListener("click", () => {
        row.remove();
        recalc();
    });
    row.querySelector(".ai-btn").addEventListener("click", () => {
        generateAiDescription(row);
    });
}

async function generateAiDescription(row) {
    const select = row.querySelector(".product-select");
    const product = productsCache.find((p) => p.id === Number(select.value));
    if (!product) return;
    try {
        const data = await api(`/ai/description?product_name=${encodeURIComponent(product.name)}`, {
            method: "GET",
            headers: { Authorization: `Bearer ${tokenPo}` }
        });
        row.querySelector(".ai-text").textContent = data.description || "No description available.";
    } catch (_err) {
        // Keep UX stable even if AI mock endpoint is unavailable.
        row.querySelector(".ai-text").textContent =
            `${product.name} is crafted for reliable procurement workflows and consistent business value.`;
    }
}

function recalc() {
    let subtotal = 0;
    for (const row of itemsTable.querySelectorAll("tr")) {
        const productId = Number(row.querySelector(".product-select").value);
        const quantity = Number(row.querySelector(".quantity-input").value || 0);
        const product = productsCache.find((p) => p.id === productId);

        if (!product) continue;
        const unitPrice = Number(product.unit_price);
        row.querySelector(".unit-price").textContent = unitPrice.toFixed(2);
        row.querySelector(".stock-level").textContent = product.stock_level;

        const lineTotal = unitPrice * Math.max(0, quantity);
        row.querySelector(".line-total").textContent = lineTotal.toFixed(2);
        subtotal += lineTotal;
    }
    const tax = subtotal * 0.05;
    document.getElementById("subtotal").textContent = subtotal.toFixed(2);
    document.getElementById("tax").textContent = tax.toFixed(2);
    document.getElementById("grandTotal").textContent = (subtotal + tax).toFixed(2);
}

async function initForm() {
    try {
        const [vendors, products] = await Promise.all([api("/vendors"), api("/products")]);
        productsCache = products;

        vendorSelect.innerHTML = vendors.map((v) => `<option value="${v.id}">${v.name}</option>`).join("");
        if (!vendors.length) {
            throw new Error("No vendors found. Create vendors first via API.");
        }
        if (!products.length) {
            throw new Error("No products found. Create products first via API.");
        }
        addRow();
    } catch (err) {
        formMessage.className = "alert alert-danger";
        formMessage.textContent = err.message;
    }
}

addRowBtn.addEventListener("click", addRow);

document.getElementById("poForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    formMessage.className = "";
    formMessage.textContent = "";

    const rows = Array.from(itemsTable.querySelectorAll("tr"));
    if (!rows.length) {
        formMessage.className = "alert alert-danger";
        formMessage.textContent = "Add at least one item row.";
        return;
    }

    const items = [];
    for (const row of rows) {
        const productId = Number(row.querySelector(".product-select").value);
        const quantity = Number(row.querySelector(".quantity-input").value);
        const product = productsCache.find((p) => p.id === productId);

        if (!product) {
            formMessage.className = "alert alert-danger";
            formMessage.textContent = "Invalid product selected.";
            return;
        }
        if (quantity <= 0) {
            formMessage.className = "alert alert-danger";
            formMessage.textContent = "Quantity must be greater than 0.";
            return;
        }
        if (quantity > product.stock_level) {
            formMessage.className = "alert alert-danger";
            formMessage.textContent = `Stock unavailable for ${product.name}.`;
            return;
        }
        items.push({
            product_id: productId,
            quantity
        });
    }

    const payload = {
        reference_no: document.getElementById("referenceNo").value.trim(),
        vendor_id: Number(vendorSelect.value),
        status: document.getElementById("status").value,
        items
    };

    try {
        await api("/purchase-orders", { method: "POST", body: JSON.stringify(payload) });
        formMessage.className = "alert alert-success";
        formMessage.textContent = "Purchase order created successfully.";
        document.getElementById("poForm").reset();
        itemsTable.innerHTML = "";
        addRow();
    } catch (err) {
        formMessage.className = "alert alert-danger";
        formMessage.textContent = err.message;
    }
});

initForm();
