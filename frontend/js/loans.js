import {
    apiRequest,
    showToast,
    renderTable,
    formatMoney
} from "./api.js";


export function initializeLoans() {

    document.getElementById("applyLoanBtn")
        .addEventListener("click", async () => {

            const loan_type =
                document.getElementById("loanType").value;

            const amount =
                document.getElementById("loanAmount").value;

            const tenure_months = Number(
                document.getElementById("loanMonths").value
            );

            try {
                const result = await apiRequest(
                    "/api/loans",
                    "POST",
                    {
                        loan_type,
                        amount,
                        tenure_months
                    }
                );

                document.getElementById("emiResult").textContent =
                    `Estimated EMI: ${formatMoney(result.emi.monthly_emi)}`;

                showToast("Loan application submitted");

                await loadLoans();

            } catch (error) {
                showToast(error.message);
            }
        });


    document.getElementById("loadLoansBtn")
        .addEventListener("click", loadLoans);
}


async function loadLoans() {

    try {
        const loans = await apiRequest("/api/loans");

        renderTable(
            "loansList",
            [
                { key: "id", label: "Loan ID" },
                { key: "loan_type", label: "Type" },
                {
                    key: "amount",
                    label: "Amount",
                    format: formatMoney
                },
                { key: "interest_rate", label: "Rate %" },
                { key: "status", label: "Status" }
            ],
            loans
        );

    } catch (error) {
        showToast(error.message);
    }
}