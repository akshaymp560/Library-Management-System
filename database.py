"""Small SQLite helper functions for the Library Management System."""

import os
import sqlite3


DATABASE_PATH = os.path.join("database", "library.db")


def get_connection(database_path=DATABASE_PATH):
    """Open a database connection and enable foreign keys."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path=DATABASE_PATH):
    """Create the database folder and tables if they do not exist."""
    database_folder = os.path.dirname(database_path)
    if database_folder:
        os.makedirs(database_folder, exist_ok=True)
    connection = get_connection(database_path)
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS books (
                book_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                category TEXT NOT NULL,
                total_copies INTEGER NOT NULL CHECK (total_copies > 0),
                available_copies INTEGER NOT NULL CHECK (available_copies >= 0)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS borrowing (
                borrowing_id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                member_id INTEGER NOT NULL,
                issue_date TEXT NOT NULL,
                return_date TEXT,
                status TEXT NOT NULL CHECK (status IN ('Issued', 'Returned')),
                FOREIGN KEY (book_id) REFERENCES books(book_id),
                FOREIGN KEY (member_id) REFERENCES members(member_id)
            )
        """)
        connection.commit()
    finally:
        connection.close()


def fetch_all(query, parameters=(), database_path=DATABASE_PATH):
    """Run a SELECT query and return all rows."""
    connection = get_connection(database_path)
    try:
        return connection.execute(query, parameters).fetchall()
    finally:
        connection.close()


def fetch_one(query, parameters=(), database_path=DATABASE_PATH):
    """Run a SELECT query and return one row."""
    connection = get_connection(database_path)
    try:
        return connection.execute(query, parameters).fetchone()
    finally:
        connection.close()


def execute_query(query, parameters=(), database_path=DATABASE_PATH):
    """Run an INSERT, UPDATE or DELETE query."""
    connection = get_connection(database_path)
    try:
        cursor = connection.execute(query, parameters)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()
