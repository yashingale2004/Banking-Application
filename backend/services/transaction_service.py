from decimal import Decimal
from fastapi import HTTPException
from database import database


def execute_transaction(
    customer_id,
    transaction_type,
    amount,
    source_account_id=None,
    target_account_id=None,
):
    amount = Decimal(str(amount))

    if (
        not amount.is_finite()
        or amount <= 0
        or amount > 10000000
        or amount.as_tuple().exponent < -2
    ):
        raise HTTPException(422, "Invalid amount")

    if transaction_type not in ("deposit", "withdraw", "transfer"):
        raise HTTPException(422, "Invalid transaction type")

    if transaction_type == "deposit":
        if source_account_id is not None or target_account_id is None:
            raise HTTPException(422, "Provide only target account")

    elif transaction_type == "withdraw":
        if source_account_id is None or target_account_id is not None:
            raise HTTPException(422, "Provide only source account")

    else:
        if (
            source_account_id is None
            or target_account_id is None
            or source_account_id == target_account_id
        ):
            raise HTTPException(422, "Two different accounts required")

    with database() as connection:
        with connection.cursor() as cursor:
            account_ids = sorted(
                {
                    account_id
                    for account_id in (source_account_id, target_account_id)
                    if account_id is not None
                }
            )

            accounts = {}

            for account_id in account_ids:
                cursor.execute(
                    """
                    SELECT *
                    FROM accounts
                    WHERE id=%s AND customer_id=%s
                    FOR UPDATE
                    """,
                    (account_id, customer_id),
                )
                account = cursor.fetchone()

                if not account:
                    raise HTTPException(404, f"Account {account_id} not found")

                if account["status"] != "active":
                    raise HTTPException(409, "Account is not active")

                accounts[account_id] = account

            if source_account_id is not None:
                source = accounts[source_account_id]

                if source["balance"] < amount:
                    raise HTTPException(409, "Insufficient balance")

                cursor.execute(
                    """
                    UPDATE accounts
                    SET balance=balance-%s
                    WHERE id=%s
                    """,
                    (amount, source_account_id),
                )

                cursor.execute(
                    """
                    INSERT INTO transactions
                    (account_id, related_account_id, transaction_type, amount)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        source_account_id,
                        target_account_id,
                        "transfer_out"
                        if transaction_type == "transfer"
                        else "withdraw",
                        amount,
                    ),
                )

            if target_account_id is not None:
                cursor.execute(
                    """
                    UPDATE accounts
                    SET balance=balance+%s
                    WHERE id=%s
                    """,
                    (amount, target_account_id),
                )

                cursor.execute(
                    """
                    INSERT INTO transactions
                    (account_id, related_account_id, transaction_type, amount)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        target_account_id,
                        source_account_id,
                        "transfer_in"
                        if transaction_type == "transfer"
                        else "deposit",
                        amount,
                    ),
                )

    return {
        "success": True,
        "transaction_type": transaction_type,
        "amount": str(amount),
    }


def get_transaction_history(customer_id, account_id):
    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM accounts
                WHERE id=%s AND customer_id=%s
                """,
                (account_id, customer_id),
            )

            if not cursor.fetchone():
                raise HTTPException(404, "Account not found")

            cursor.execute(
                """
                SELECT *
                FROM transactions
                WHERE account_id=%s
                ORDER BY id DESC
                LIMIT 100
                """,
                (account_id,),
            )

            return cursor.fetchall()
