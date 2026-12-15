from fastapi import HTTPException
from database import database


LOAN_PRODUCTS = {
    "personal": 12.0,
    "home": 8.5,
    "education": 10.0,
}


def calculate_emi(principal, annual_rate, months):
    principal = float(principal)
    annual_rate = float(annual_rate)
    months = int(months)

    if (
        principal <= 0
        or principal > 10000000
        or not 0 <= annual_rate <= 50
        or not 1 <= months <= 480
    ):
        raise HTTPException(422, "Invalid EMI inputs")

    monthly_rate = annual_rate / 1200

    if monthly_rate == 0:
        emi = principal / months
    else:
        factor = (1 + monthly_rate) ** months
        emi = (principal * monthly_rate * factor) / (factor - 1)

    return {
        "monthly_emi": round(emi, 2),
        "total_payment": round(emi * months, 2),
        "total_interest": round(emi * months - principal, 2),
    }


def create_loan(customer_id, data):
    if data.loan_type not in LOAN_PRODUCTS:
        raise HTTPException(422, "Invalid loan product")

    rate = LOAN_PRODUCTS[data.loan_type]

    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO loans
                (customer_id, loan_type, amount, interest_rate, tenure_months)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    customer_id,
                    data.loan_type,
                    data.amount,
                    rate,
                    data.tenure_months,
                ),
            )
            loan_id = cursor.lastrowid

    return {
        "loan_id": loan_id,
        "status": "submitted",
        "emi": calculate_emi(
            data.amount,
            rate,
            data.tenure_months,
        ),
    }


def get_loans(customer_id):
    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM loans
                WHERE customer_id=%s
                ORDER BY id DESC
                """,
                (customer_id,),
            )
            return cursor.fetchall()
