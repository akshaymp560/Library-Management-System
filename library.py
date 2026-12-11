"""Book, Member and Library classes for the application."""

from datetime import date
import sqlite3

import database


class Book:
    def __init__(self, book_id, title, author, category, total_copies, available_copies=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.total_copies = total_copies
        if available_copies is None:
            self.available_copies = total_copies
        else:
            self.available_copies = available_copies


class Member:
    def __init__(self, member_id, name, email, phone):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.phone = phone


class Library:
    def __init__(self, database_path=database.DATABASE_PATH):
        self.database_path = database_path
        database.initialize_database(database_path)

    def add_book(self, book):
        self._validate_book(book)
        query = """
            INSERT INTO books
            (book_id, title, author, category, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        try:
            database.execute_query(query, (book.book_id, book.title, book.author,
                                           book.category, book.total_copies,
                                           book.available_copies), self.database_path)
            return True, "Book added successfully."
        except sqlite3.IntegrityError:
            return False, "Book ID already exists or the book details are invalid."

    def get_books(self):
        return database.fetch_all("SELECT * FROM books ORDER BY book_id",
                                  database_path=self.database_path)

    def search_books(self, search_text):
        search_text = search_text.strip()
        if not search_text:
            return self.get_books()
        query = """
            SELECT * FROM books
            WHERE CAST(book_id AS TEXT) LIKE ? OR title LIKE ? OR author LIKE ?
            ORDER BY book_id
        """
        value = "%" + search_text + "%"
        return database.fetch_all(query, (value, value, value), self.database_path)

    def add_member(self, member):
        self._validate_member(member)
        query = """
            INSERT INTO members (member_id, name, email, phone)
            VALUES (?, ?, ?, ?)
        """
        try:
            database.execute_query(query, (member.member_id, member.name,
                                           member.email, member.phone), self.database_path)
            return True, "Member registered successfully."
        except sqlite3.IntegrityError:
            return False, "Member ID already exists."

    def get_members(self):
        return database.fetch_all("SELECT * FROM members ORDER BY member_id",
                                  database_path=self.database_path)

    def search_members(self, search_text):
        search_text = search_text.strip()
        if not search_text:
            return self.get_members()
        query = """
            SELECT * FROM members
            WHERE CAST(member_id AS TEXT) LIKE ? OR name LIKE ?
            ORDER BY member_id
        """
        value = "%" + search_text + "%"
        return database.fetch_all(query, (value, value), self.database_path)

    def issue_book(self, book_id, member_id):
        connection = database.get_connection(self.database_path)
        try:
            book = connection.execute("SELECT * FROM books WHERE book_id = ?",
                                      (book_id,)).fetchone()
            member = connection.execute("SELECT * FROM members WHERE member_id = ?",
                                        (member_id,)).fetchone()
            if book is None:
                return False, "Book does not exist."
            if member is None:
                return False, "Member does not exist."
            if book["available_copies"] <= 0:
                return False, "No copies of this book are available."

            active_record = connection.execute("""
                SELECT borrowing_id FROM borrowing
                WHERE book_id = ? AND member_id = ? AND status = 'Issued'
            """, (book_id, member_id)).fetchone()
            if active_record is not None:
                return False, "This member already has an active copy of this book."

            connection.execute("""
                INSERT INTO borrowing (book_id, member_id, issue_date, status)
                VALUES (?, ?, ?, 'Issued')
            """, (book_id, member_id, date.today().isoformat()))
            connection.execute("""
                UPDATE books SET available_copies = available_copies - 1
                WHERE book_id = ?
            """, (book_id,))
            connection.commit()
            return True, "Book issued successfully."
        except sqlite3.Error as error:
            connection.rollback()
            return False, "The issue operation failed: " + str(error)
        finally:
            connection.close()

    def return_book(self, borrowing_id):
        connection = database.get_connection(self.database_path)
        try:
            record = connection.execute("SELECT * FROM borrowing WHERE borrowing_id = ?",
                                       (borrowing_id,)).fetchone()
            if record is None:
                return False, "Borrowing record does not exist."
            if record["status"] == "Returned":
                return False, "This book has already been returned."

            connection.execute("""
                UPDATE borrowing SET return_date = ?, status = 'Returned'
                WHERE borrowing_id = ? AND status = 'Issued'
            """, (date.today().isoformat(), borrowing_id))
            connection.execute("""
                UPDATE books SET available_copies = available_copies + 1
                WHERE book_id = ?
            """, (record["book_id"],))
            connection.commit()
            return True, "Book returned successfully."
        except sqlite3.Error as error:
            connection.rollback()
            return False, "The return operation failed: " + str(error)
        finally:
            connection.close()

    def get_borrowing_history(self, status=None):
        query = """
            SELECT borrowing.borrowing_id, borrowing.book_id, borrowing.member_id,
                   books.title, members.name, borrowing.issue_date,
                   borrowing.return_date, borrowing.status
            FROM borrowing
            JOIN books ON borrowing.book_id = books.book_id
            JOIN members ON borrowing.member_id = members.member_id
        """
        parameters = ()
        if status in ("Issued", "Returned"):
            query += " WHERE borrowing.status = ?"
            parameters = (status,)
        query += " ORDER BY borrowing.borrowing_id DESC"
        return database.fetch_all(query, parameters, self.database_path)

    def get_summary(self):
        books = database.fetch_one("SELECT COALESCE(SUM(total_copies), 0) AS total FROM books",
                                   database_path=self.database_path)
        available = database.fetch_one("SELECT COALESCE(SUM(available_copies), 0) AS total FROM books",
                                       database_path=self.database_path)
        members = database.fetch_one("SELECT COUNT(*) AS total FROM members",
                                     database_path=self.database_path)
        issued = database.fetch_one("SELECT COUNT(*) AS total FROM borrowing WHERE status = 'Issued'",
                                    database_path=self.database_path)
        return books["total"], members["total"], issued["total"], available["total"]

    def get_category_counts(self):
        query = "SELECT category, COUNT(*) AS book_count FROM books GROUP BY category ORDER BY category"
        return database.fetch_all(query, database_path=self.database_path)

    @staticmethod
    def _validate_book(book):
        if not book.title.strip() or not book.author.strip() or not book.category.strip():
            raise ValueError("Title, author and category are required.")
        if not isinstance(book.book_id, int) or book.book_id <= 0:
            raise ValueError("Book ID must be a positive whole number.")
        if not isinstance(book.total_copies, int) or book.total_copies <= 0:
            raise ValueError("Total copies must be a positive whole number.")

    @staticmethod
    def _validate_member(member):
        if not member.name.strip() or not member.email.strip() or not member.phone.strip():
            raise ValueError("Name, email and phone are required.")
        if not isinstance(member.member_id, int) or member.member_id <= 0:
            raise ValueError("Member ID must be a positive whole number.")
