# Library Management System

A beginner-friendly library application built with Python, SQLite and Streamlit.

## Features

- Add, search and view books.
- Register and search members.
- Issue available books and prevent duplicate active issues.
- Return books and update available copies.
- View active and returned borrowing records.
- Dashboard totals and a simple category chart.

## Project structure

```text
Library Management System/
├── app.py                 # Streamlit interface
├── database.py            # SQLite connections, tables and queries
├── library.py             # Book, Member and Library classes
├── requirements.txt       # Python dependency
├── README.md
└── database/
    └── library.db        # Created automatically on first run
```

`app.py` collects input and displays messages. It calls methods in `library.py`.
The `Library` class validates input and coordinates database operations.
`database.py` opens SQLite connections, creates tables and runs parameterized queries.

## Installation and use

1. Create and activate a virtual environment if desired.
2. Install the dependency:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:

   ```bash
   streamlit run app.py
   ```

The database and its three tables are created automatically. Use a positive unique
ID when adding a book or member. Books are not deleted by this application because
historical borrowing records refer to them; this preserves the library history.

## Basic workflow

Add books first, register members next, and then use **Issue Book**. When a book is
returned, use **Return Book** and select its active borrowing record. Issue and return
updates use one SQLite transaction, so the borrowing row and book copy count stay
consistent when an operation succeeds.

## Known limitations

- There is no login or librarian role management.
- Email and phone values are required but are not checked against a strict format.
- Books and members are intentionally not deleted through the interface.
- Dates use the computer's current local date.
