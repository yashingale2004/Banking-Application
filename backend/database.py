import pymysql
from contextlib import contextmanager
from config import settings


def get_connection():
    return pymysql.connect(
        host=settings.TIDB_HOST,
        port=settings.TIDB_PORT,
        user=settings.TIDB_USER,
        password=settings.TIDB_PASSWORD,
        database=settings.TIDB_DATABASE,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
        ssl={"check_hostname": True}
    )


@contextmanager
def database():
    connection = get_connection()

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():

    queries = [

        """
        CREATE TABLE IF NOT EXISTS customers (
            id BIGINT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(190) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            status VARCHAR(20) DEFAULT 'active'
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS accounts (
            id BIGINT PRIMARY KEY AUTO_INCREMENT,
            customer_id BIGINT NOT NULL,
            account_type VARCHAR(20) NOT NULL,
            balance DECIMAL(15,2) DEFAULT 0,
            status VARCHAR(20) DEFAULT 'active',
            INDEX(customer_id)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS transactions (
            id BIGINT PRIMARY KEY AUTO_INCREMENT,
            account_id BIGINT NOT NULL,
            related_account_id BIGINT NULL,
            transaction_type VARCHAR(30) NOT NULL,
            amount DECIMAL(15,2) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX(account_id)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS loans (
            id BIGINT PRIMARY KEY AUTO_INCREMENT,
            customer_id BIGINT NOT NULL,
            loan_type VARCHAR(30) NOT NULL,
            amount DECIMAL(15,2) NOT NULL,
            interest_rate DECIMAL(6,2) NOT NULL,
            tenure_months INT NOT NULL,
            status VARCHAR(20) DEFAULT 'submitted',
            INDEX(customer_id)
        )
        """
    ]

    with database() as connection:
        with connection.cursor() as cursor:
            for query in queries:
                cursor.execute(query)