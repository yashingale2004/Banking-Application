import hashlib
import hmac
import secrets

from fastapi import HTTPException
from database import database


def hash_password(password, salt=None):

    salt = salt or secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        250000
    )

    return f"{salt}:{password_hash.hex()}"


def verify_password(password, stored_hash):

    try:
        salt = stored_hash.split(":")[0]

        generated_hash = hash_password(
            password,
            salt
        )

        return hmac.compare_digest(
            generated_hash,
            stored_hash
        )

    except Exception:
        return False


def create_customer(data):

    with database() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT id FROM customers WHERE email=%s",
                (data.email.lower(),)
            )

            if cursor.fetchone():
                raise HTTPException(
                    409,
                    "Email already registered"
                )

            cursor.execute(
                """
                INSERT INTO customers
                (name, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (
                    data.name,
                    data.email.lower(),
                    hash_password(data.password)
                )
            )

            return {
                "customer_id": cursor.lastrowid,
                "message": "Customer registered"
            }


def authenticate_customer(email, password):

    with database() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT * FROM customers
                WHERE email=%s AND status='active'
                """,
                (email.lower(),)
            )

            customer = cursor.fetchone()

    if not customer:
        raise HTTPException(401, "Invalid credentials")

    if not verify_password(
        password,
        customer["password_hash"]
    ):
        raise HTTPException(401, "Invalid credentials")

    return customer


def get_customer(customer_id):

    with database() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, name, email, status
                FROM customers
                WHERE id=%s
                """,
                (customer_id,)
            )

            customer = cursor.fetchone()

    if not customer or customer["status"] != "active":
        raise HTTPException(401, "Customer not active")

    return customer


def update_customer(customer_id, name):

    with database() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                UPDATE customers
                SET name=%s
                WHERE id=%s AND status='active'
                """,
                (name, customer_id)
            )

    return {"message": "Customer updated"}


def deactivate_customer(customer_id):

    with database() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM accounts
                WHERE customer_id=%s
                AND status='active'
                """,
                (customer_id,)
            )

            if cursor.fetchone()["total"] > 0:
                raise HTTPException(
                    409,
                    "Close all accounts first"
                )

            cursor.execute(
                """
                UPDATE customers
                SET status='inactive'
                WHERE id=%s
                """,
                (customer_id,)
            )

    return {"message": "Customer deactivated"}