"""Streamlit user interface for the Library Management System."""

import streamlit as st

from library import Book, Library, Member


st.set_page_config(page_title="Library Management System", page_icon="📚", layout="wide")
library = Library()


def show_rows(rows):
    """Convert SQLite rows to dictionaries for Streamlit tables."""
    return [dict(row) for row in rows]


def show_message(success, message):
    if success:
        st.success(message)
    else:
        st.error(message)


st.title("📚 Library Management System")
st.caption("A simple library dashboard built with Python, SQLite and Streamlit.")
page = st.sidebar.radio(
    "Choose a section",
    ["Dashboard", "Book Management", "Member Management", "Issue Book", "Return Book", "Borrowing History"],
)

if page == "Dashboard":
    st.header("Dashboard Overview")
    total_books, total_members, issued_books, available_copies = library.get_summary()
    first, second, third, fourth = st.columns(4)
    first.metric("Total Book Copies", total_books)
    second.metric("Registered Members", total_members)
    third.metric("Currently Issued", issued_books)
    fourth.metric("Available Copies", available_copies)

    category_rows = library.get_category_counts()
    if category_rows:
        st.subheader("Books by Category")
        category_data = {row["category"]: row["book_count"] for row in category_rows}
        st.bar_chart(category_data)
    else:
        st.info("Add books to see the category chart.")

elif page == "Book Management":
    st.header("Book Management")
    with st.form("add_book_form"):
        st.subheader("Add a New Book")
        book_id = st.number_input("Book ID", min_value=1, step=1, value=1)
        title = st.text_input("Title")
        author = st.text_input("Author")
        category = st.text_input("Category")
        total_copies = st.number_input("Total Copies", min_value=1, step=1, value=1)
        submitted = st.form_submit_button("Add Book")
        if submitted:
            try:
                new_book = Book(int(book_id), title, author, category, int(total_copies))
                success, message = library.add_book(new_book)
                show_message(success, message)
            except ValueError as error:
                st.error(str(error))

    st.subheader("Book Inventory")
    search = st.text_input("Search by book ID, title or author")
    books = library.search_books(search)
    if books:
        st.dataframe(show_rows(books), use_container_width=True, hide_index=True)
    else:
        st.info("No books found.")

elif page == "Member Management":
    st.header("Member Management")
    with st.form("member_form"):
        st.subheader("Register a Member")
        member_id = st.number_input("Member ID", min_value=1, step=1, value=1)
        name = st.text_input("Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        submitted = st.form_submit_button("Register Member")
        if submitted:
            try:
                new_member = Member(int(member_id), name, email, phone)
                success, message = library.add_member(new_member)
                show_message(success, message)
            except ValueError as error:
                st.error(str(error))

    st.subheader("Registered Members")
    search = st.text_input("Search by member ID or name")
    members = library.search_members(search)
    if members:
        st.dataframe(show_rows(members), use_container_width=True, hide_index=True)
    else:
        st.info("No members found.")

elif page == "Issue Book":
    st.header("Issue a Book")
    members = library.get_members()
    books = [row for row in library.get_books() if row["available_copies"] > 0]
    if not members:
        st.info("Register a member before issuing a book.")
    elif not books:
        st.info("No available books to issue.")
    else:
        member_options = {str(row["member_id"]) + " - " + row["name"]: row["member_id"] for row in members}
        book_options = {str(row["book_id"]) + " - " + row["title"]: row["book_id"] for row in books}
        selected_member = st.selectbox("Member", list(member_options))
        selected_book = st.selectbox("Book", list(book_options))
        if st.button("Issue Book"):
            success, message = library.issue_book(member_options[selected_member], book_options[selected_book])
            show_message(success, message)

elif page == "Return Book":
    st.header("Return a Book")
    active_records = library.get_borrowing_history("Issued")
    if not active_records:
        st.info("There are no active borrowing records.")
    else:
        st.dataframe(show_rows(active_records), use_container_width=True, hide_index=True)
        options = {"Borrowing " + str(row["borrowing_id"]) + " - " + row["title"]: row["borrowing_id"] for row in active_records}
        selected = st.selectbox("Active borrowing record", list(options))
        if st.button("Process Return"):
            success, message = library.return_book(options[selected])
            show_message(success, message)

elif page == "Borrowing History":
    st.header("Borrowing History")
    status = st.selectbox("Filter by status", ["All", "Issued", "Returned"])
    selected_status = None if status == "All" else status
    records = library.get_borrowing_history(selected_status)
    if records:
        st.dataframe(show_rows(records), use_container_width=True, hide_index=True)
    else:
        st.info("No borrowing records found.")
