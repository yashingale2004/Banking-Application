import {
    apiRequest,
    showToast,
    renderTable,
    formatMoney
} from "./api.js";

import { loadAccounts } from "./accounts.js";


export function initializeTransactions() {

    document.getElementById("submitTransactionBtn")
        .addEventListener("click", async () => {

            const transaction_type =
                document.getElementById("transactionType").value;

            const amount =
                document.getElementById("transactionAmount").value;

            const sourceValue =
                document.getElementById("sourceAccount").value;

            const targetValue =
                document.getElementById("targetAccount").value;

            const source_account_id =
                sourceValue ? Number(sourceValue) : null;

            const target_account_id =
                targetValue ? Number(targetValue) : null;

            const payload = {
                transaction_type,
                amount,
                source_account_id,
                target_account_id
            };

            if (!confirm(
                `Confirm simulated ${transaction_type} of ₹${amount}?`
            )) {
                return;
            }

            try {
                await apiRequest(
                    "/api/transactions",
                    "POST",
                    payload
                );

                showToast("Transaction successful");

                await loadAccounts();

            } catch (error) {
                showToast(error.message);
            }
        });


    document.getElementById("loadHistoryBtn")
        .addEventListener("click", async () => {

            const accountId =
                document.getElementById("historyAccountId").value;

            if (!accountId) {
                showToast("Enter an account ID");
                return;
            }

            try {
                const transactions = await apiRequest(
                    `/api/transactions/${accountId}`
                );

                renderTable(
                    "transactionHistory",
                    [
                        { key: "id", label: "ID" },
                        {
                            key: "transaction_type",
                            label: "Type"
                        },
                        {
                            key: "amount",
                            label: "Amount",
                            format: formatMoney
                        },
                        {
                            key: "created_at",
                            label: "Date"
                        }
                    ],
                    transactions
                );

            } catch (error) {
                showToast(error.message);
            }
        });
}