import {
    apiRequest,
    showToast,
    formatMoney,
    renderTable
} from "./api.js";


export async function loadAccounts() {

    const accounts = await apiRequest("/api/accounts");

    const activeAccounts = accounts.filter(
        account => account.status === "active"
    );

    const totalBalance = activeAccounts.reduce(
        (sum, account) => sum + Number(account.balance),
        0
    );

    document.getElementById("totalBalance").textContent =
        formatMoney(totalBalance);

    document.getElementById("totalAccounts").textContent =
        activeAccounts.length;

    const columns = [
        { key: "id", label: "Account ID" },
        { key: "account_type", label: "Type" },
        {
            key: "balance",
            label: "Balance",
            format: formatMoney
        },
        { key: "status", label: "Status" }
    ];

    renderTable("accountsList", columns, accounts);

    renderTable("dashboardAccounts", columns, accounts);
}


export function initializeAccounts() {

    document.getElementById("createAccountBtn")
        .addEventListener("click", async () => {

            const account_type =
                document.getElementById("accountType").value;

            try {
                await apiRequest(
                    "/api/accounts",
                    "POST",
                    { account_type }
                );

                showToast("Account created successfully");

                await loadAccounts();

            } catch (error) {
                showToast(error.message);
            }
        });
}