from fastapi import HTTPException
from database import database


def create_account(customer_id, account_type):
    if account_type not in ("savings", "current"):
        raise HTTPException(422, "Invalid account type")

    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO accounts
                (customer_id, account_type, balance)
                VALUES (%s, %s, 0)
                """,
                (customer_id, account_type),
            )
            account_id = cursor.lastrowid

    return {
        "account_id": account_id,
        "message": "Account created successfully",
    }


def get_accounts(customer_id):
    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM accounts
                WHERE customer_id=%s
                ORDER BY id
                """,
                (customer_id,),
            )
            return cursor.fetchall()


def get_account(customer_id, account_id):
    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM accounts
                WHERE id=%s AND customer_id=%s
                """,
                (account_id, customer_id),
            )
            account = cursor.fetchone()

    if not account:
        raise HTTPException(404, "Account not found")

    return account


def update_account(customer_id, account_id, account_type):
    if account_type not in ("savings", "current"):
        raise HTTPException(422, "Invalid account type")

    account = get_account(customer_id, account_id)

    if account["status"] != "active":
        raise HTTPException(409, "Account is closed")

    with database() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE accounts
                SET account_type=%s
                WHERE id=%s AND customer_id=%s
                """,
                (account_type, account_id, customer_id),
            )

    return {"message": "Account updated"}


def close_account(customer_id, account_id):
    with database() as connection:
        with connection.cursor() as cursor:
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
                raise HTTPException(404, "Account not found")

            if account["status"] != "active":
                raise HTTPException(409, "Already closed")

            if account["balance"] != 0:
                raise HTTPException(409, "Balance must be zero")

            cursor.execute(
                """
                UPDATE accounts
                SET status='closed'
                WHERE id=%s
                """,
                (account_id,),
            )

    return {"message": "Account closed"}
