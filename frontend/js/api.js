export const API_BASE_URL =
    "https://banking-application-oszq.onrender.com";

let token = sessionStorage.getItem("bank_token");

export function getToken() {
    return token;
}

export function setToken(value) {
    token = value;

    if (value) {
        sessionStorage.setItem("bank_token", value);
    } else {
        sessionStorage.removeItem("bank_token");
    }
}

export async function apiRequest(
    endpoint,
    method = "GET",
    body = null
) {

    const headers = {};

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    if (body !== null) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(
        `${API_BASE_URL}${endpoint}`,
        {
            method,
            headers,
            body: body !== null
                ? JSON.stringify(body)
                : undefined
        }
    );

    const result = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof result.detail === "string"
                ? result.detail
                : JSON.stringify(result.detail || result)
        );
    }

    return result;
}

export function showToast(message) {

    const toast = document.getElementById("toast");

    toast.textContent = message;
    toast.style.display = "block";

    setTimeout(() => {
        toast.style.display = "none";
    }, 3500);
}

export function formatMoney(amount) {

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(Number(amount));
}

export function renderTable(containerId, columns, rows) {

    const container = document.getElementById(containerId);
    container.replaceChildren();

    if (!rows.length) {
        container.textContent = "No records available.";
        return;
    }

    const table = document.createElement("table");

    const header = document.createElement("tr");

    columns.forEach(column => {
        const th = document.createElement("th");
        th.textContent = column.label;
        header.appendChild(th);
    });

    table.appendChild(header);

    rows.forEach(row => {

        const tr = document.createElement("tr");

        columns.forEach(column => {

            const td = document.createElement("td");

            const value = row[column.key];

            td.textContent = column.format
                ? column.format(value)
                : String(value ?? "");

            tr.appendChild(td);
        });

        table.appendChild(tr);
    });

    container.appendChild(table);
}

import { loadAccounts, initializeAccounts } from "./accounts.js";
import { initializeTransactions } from "./transactions.js";
import { initializeLoans } from "./loans.js";
import { initializeChatbot } from "./chatbot.js";


window.showPage = function (pageId) {

    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    document.getElementById(pageId).classList.add("active");

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.toggle(
            "active",
            link.dataset.page === pageId
        );
    });

    document.getElementById("pageTitle").textContent =
        pageId.charAt(0).toUpperCase() + pageId.slice(1);
};


async function showDashboard() {

    document.getElementById("loginScreen").hidden = true;
    document.getElementById("app").hidden = false;

    const customer = await apiRequest("/api/customers/me");

    document.getElementById("customerName").textContent =
        customer.name;

    document.querySelector(".avatar").textContent =
        customer.name.charAt(0).toUpperCase();

    await loadAccounts();
}


document.querySelectorAll(".nav-link").forEach(button => {

    button.addEventListener("click", () => {
        window.showPage(button.dataset.page);
    });

});


document.getElementById("loginBtn").addEventListener(
    "click",
    async () => {

        try {
            const email = document.getElementById("loginEmail").value;
            const password = document.getElementById("loginPassword").value;

            const result = await apiRequest(
                "/api/customers/login",
                "POST",
                { email, password }
            );

            setToken(result.access_token);

            await showDashboard();

        } catch (error) {
            document.getElementById("loginMessage").textContent =
                error.message;
        }
    }
);


document.getElementById("registerBtn").addEventListener(
    "click",
    async () => {

        try {
            const name = document.getElementById("registerName").value;
            const email = document.getElementById("loginEmail").value;
            const password = document.getElementById("loginPassword").value;

            await apiRequest(
                "/api/customers/register",
                "POST",
                { name, email, password }
            );

            showToast("Registration successful. Please sign in.");

        } catch (error) {
            showToast(error.message);
        }
    }
);


document.getElementById("logoutBtn").addEventListener(
    "click",
    () => {

        setToken(null);

        document.getElementById("app").hidden = true;
        document.getElementById("loginScreen").hidden = false;
    }
);


document.getElementById("uploadDocumentBtn").addEventListener(
    "click",
    async () => {

        const file = document.getElementById("documentFile").files[0];

        if (!file) {
            showToast("Please select a document.");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch(
                `${API_BASE_URL}/api/documents/upload`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${getToken()}`
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(JSON.stringify(result.detail));
            }

            document.getElementById("uploadResult").textContent =
                `Document indexed successfully. Chunks: ${result.chunks}`;

        } catch (error) {
            showToast(error.message);
        }
    }
);


initializeAccounts();
initializeTransactions();
initializeLoans();
initializeChatbot();

if (getToken()) {
    showDashboard().catch(() => {
        setToken(null);
        document.getElementById("app").hidden = true;
        document.getElementById("loginScreen").hidden = false;
    });
}