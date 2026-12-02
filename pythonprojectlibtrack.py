import csv
from datetime import date, timedelta

# LibTrack - Library Management System
# Course: Computational Thinking and Programming (2026CSAE100)
#
# Team Members:
# Prisha Sharma - S26CSEU0182
# Apurva Jain - S26CSEU0175
# Shruti Jaiswal - S26CSEU0185
# Akshita Mandilya - S26CSEU0177
# Prapti Singh - S26CSEU0169

BOOKS_FILE = "books.csv"
LOANS_FILE = "loans.csv"
RESERVATIONS_FILE = "reservations.csv"

BOOK_FIELDS = ["ID", "Title", "Author", "Category", "Copies"]
LOAN_FIELDS = [
    "LoanID", "Student", "Phone", "BookID",
    "IssueDate", "DueDate", "Returned"
]
RESERVATION_FIELDS = ["Student", "Phone", "BookID"]


# -------------------- FILE HANDLING --------------------

def create_files():
    try:
        open(BOOKS_FILE, "r").close()
    except FileNotFoundError:
        with open(BOOKS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(BOOK_FIELDS)

    try:
        open(LOANS_FILE, "r").close()
    except FileNotFoundError:
        with open(LOANS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(LOAN_FIELDS)

    try:
        open(RESERVATIONS_FILE, "r").close()
    except FileNotFoundError:
        with open(RESERVATIONS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(RESERVATION_FIELDS)


def load_records(filename):
    with open(filename, "r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def save_records(filename, headings, records):
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headings)
        writer.writeheader()
        writer.writerows(records)


# -------------------- INPUT VALIDATION --------------------

def get_text(message):
    while True:
        value = input(message).strip()

        if value:
            return value

        print("This field cannot be empty.")


def get_positive_number(message):
    while True:
        try:
            number = int(input(message))

            if number > 0:
                return number

            print("Enter a number greater than zero.")

        except ValueError:
            print("Enter a valid whole number.")


def get_phone():
    while True:
        phone = input("Student phone number (10 digits): ").strip()

        if phone.isdigit() and len(phone) == 10:
            return phone

        print("Enter a valid 10-digit phone number.")


# -------------------- BOOK INVENTORY --------------------

def available_copies(book, loans):
    borrowed = 0

    for loan in loans:
        if loan["BookID"] == book["ID"] and loan["Returned"] == "No":
            borrowed += 1

    return int(book["Copies"]) - borrowed


def find_book(book_id, books):
    for book in books:
        if book["ID"].lower() == book_id.lower():
            return book

    return None


def add_book():
    books = load_records(BOOKS_FILE)

    book_id = get_text("Book ID: ")
    title = get_text("Book title: ")
    author = get_text("Author: ")
    category = get_text("Category: ")
    copies = get_positive_number("Total copies: ")

    for book in books:
        if book["ID"].lower() == book_id.lower():
            print("That book ID already exists.")
            return

        if (book["Title"].lower() == title.lower()
                and book["Author"].lower() == author.lower()):
            print("Warning: this title and author are already listed.")
            answer = input(
                "Add another record anyway? (y/n): "
            ).strip().lower()

            if answer != "y":
                print("Book not added.")
                return

    books.append({
        "ID": book_id,
        "Title": title,
        "Author": author,
        "Category": category,
        "Copies": str(copies)
    })

    save_records(BOOKS_FILE, BOOK_FIELDS, books)
    print("Book added successfully.")


def remove_book():
    books = load_records(BOOKS_FILE)
    loans = load_records(LOANS_FILE)
    reservations = load_records(RESERVATIONS_FILE)

    book_id = get_text("Book ID to remove: ")
    book = find_book(book_id, books)

    if book is None:
        print("Book ID not found.")
        return

    for loan in loans:
        if (loan["BookID"].lower() == book["ID"].lower()
                and loan["Returned"] == "No"):
            print("Cannot remove a book with an active loan.")
            return

    for reservation in reservations:
        if reservation["BookID"].lower() == book["ID"].lower():
            print("Cannot remove a book with reservations.")
            return

    answer = input(
        "Remove '" + book["Title"] + "'? (y/n): "
    ).strip().lower()

    if answer == "y":
        books.remove(book)
        save_records(BOOKS_FILE, BOOK_FIELDS, books)
        print("Book removed successfully.")
    else:
        print("Removal cancelled.")


def view_books():
    books = load_records(BOOKS_FILE)
    loans = load_records(LOANS_FILE)

    if not books:
        print("No books have been added yet.")
        return

    print("\n--- BOOK INVENTORY ---")

    for book in books:
        print(
            "ID:", book["ID"],
            "| Title:", book["Title"],
            "| Author:", book["Author"],
            "| Category:", book["Category"],
            "| Total:", book["Copies"],
            "| Available:", available_copies(book, loans)
        )


def search_books():
    books = load_records(BOOKS_FILE)
    loans = load_records(LOANS_FILE)

    search = get_text("Search by ID, title or author: ").lower()
    found = False

    for book in books:
        if (search in book["ID"].lower()
                or search in book["Title"].lower()
                or search in book["Author"].lower()):
            print(
                "ID:", book["ID"],
                "| Title:", book["Title"],
                "| Author:", book["Author"],
                "| Category:", book["Category"],
                "| Available:", available_copies(book, loans)
            )
            found = True

    if not found:
        print("No matching book found.")


# -------------------- ISSUE AND RETURN --------------------

def next_loan_id(loans):
    highest_id = 0

    for loan in loans:
        try:
            highest_id = max(highest_id, int(loan["LoanID"]))
        except (ValueError, KeyError):
            pass

    return highest_id + 1


def issue_to_student(book, student, phone):
    loans = load_records(LOANS_FILE)

    if available_copies(book, loans) <= 0:
        print("No copies are currently available.")
        return False

    for loan in loans:
        if (loan["Student"].lower() == student.lower()
                and loan["BookID"] == book["ID"]
                and loan["Returned"] == "No"):
            print("This student already has an active loan for this book.")
            return False

    issue_date = date.today()
    due_date = issue_date + timedelta(days=14)

    loans.append({
        "LoanID": str(next_loan_id(loans)),
        "Student": student,
        "Phone": phone,
        "BookID": book["ID"],
        "IssueDate": str(issue_date),
        "DueDate": str(due_date),
        "Returned": "No"
    })

    save_records(LOANS_FILE, LOAN_FIELDS, loans)

    print("Book issued successfully.")
    print("Loan ID:", loans[-1]["LoanID"])
    print("Issue date:", issue_date)
    print("Due date:", due_date)

    return True


def issue_book():
    books = load_records(BOOKS_FILE)

    book_id = get_text("Book ID to issue: ")
    book = find_book(book_id, books)

    if book is None:
        print("Book ID not found.")
        return

    loans = load_records(LOANS_FILE)

    if available_copies(book, loans) <= 0:
        print("No copies available. You can reserve this book.")
        return

    student = get_text("Student name: ")
    phone = get_phone()

    issue_to_student(book, student, phone)


def view_active_loans():
    loans = load_records(LOANS_FILE)
    found = False

    print("\n--- ACTIVE LOANS ---")

    for loan in loans:
        if loan["Returned"] == "No":
            print(
                "Loan ID:", loan["LoanID"],
                "| Student:", loan["Student"],
                "| Phone:", loan.get("Phone", ""),
                "| Book ID:", loan["BookID"],
                "| Due date:", loan["DueDate"]
            )
            found = True

    if not found:
        print("No active loans.")


def calculate_fine(due_date_text, return_date):
    due_date = date.fromisoformat(due_date_text)
    overdue_days = max(0, (return_date - due_date).days)

    return overdue_days, overdue_days * 5


def return_book():
    loans = load_records(LOANS_FILE)
    loan_id = get_text("Enter Loan ID: ")

    for loan in loans:
        if loan["LoanID"] == loan_id and loan["Returned"] == "No":
            overdue_days, fine = calculate_fine(
                loan["DueDate"], date.today()
            )

            loan["Returned"] = "Yes"
            save_records(LOANS_FILE, LOAN_FIELDS, loans)

            print("Book returned successfully.")
            print("Overdue days:", overdue_days)
            print("Fine: Rs.", fine)

            reservations = load_records(RESERVATIONS_FILE)

            for reservation in reservations:
                if reservation["BookID"] == loan["BookID"]:
                    print(
                        "Next student in reservation queue:",
                        reservation["Student"]
                    )
                    print("Phone:", reservation.get("Phone", ""))
                    print("Contact this student about the available copy.")
                    break

            return

    print("No active loan found with that Loan ID.")


# -------------------- RESERVATIONS --------------------

def reserve_book():
    books = load_records(BOOKS_FILE)
    reservations = load_records(RESERVATIONS_FILE)

    book_id = get_text("Book ID to reserve: ")
    book = find_book(book_id, books)

    if book is None:
        print("Book ID not found.")
        return

    student = get_text("Student name: ")
    phone = get_phone()

    for reservation in reservations:
        if (reservation["BookID"] == book["ID"]
                and reservation["Student"].lower() == student.lower()):
            print("This student already reserved this book.")
            return

    reservations.append({
        "Student": student,
        "Phone": phone,
        "BookID": book["ID"]
    })

    save_records(
        RESERVATIONS_FILE,
        RESERVATION_FIELDS,
        reservations
    )

    position = 0

    for item in reservations:
        if item["BookID"] == book["ID"]:
            position += 1

            if item["Student"].lower() == student.lower():
                break

    print("Reservation saved.")
    print("Waiting-list position:", position)


def view_reservations():
    reservations = load_records(RESERVATIONS_FILE)

    if not reservations:
        print("No reservations yet.")
        return

    print("\n--- RESERVATION QUEUE ---")

    for position, item in enumerate(reservations, start=1):
        print(
            "Entry:", position,
            "| Book ID:", item["BookID"],
            "| Student:", item["Student"],
            "| Phone:", item.get("Phone", "")
        )


def fulfil_reservation():
    reservations = load_records(RESERVATIONS_FILE)
    books = load_records(BOOKS_FILE)

    book_id = get_text("Book ID for reservation fulfilment: ")
    book = find_book(book_id, books)

    if book is None:
        print("Book ID not found.")
        return

    queue_index = None

    for index, item in enumerate(reservations):
        if item["BookID"] == book["ID"]:
            queue_index = index
            break

    if queue_index is None:
        print("There are no reservations for this book.")
        return

    loans = load_records(LOANS_FILE)

    if available_copies(book, loans) <= 0:
        print("No copies are available yet.")
        print("The reservation remains in the queue.")
        return

    reservation = reservations[queue_index]

    print("Next reservation:", reservation["Student"])
    print("Phone:", reservation.get("Phone", ""))

    confirm = input(
        "Issue an available copy to this student? (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("Reservation left unchanged.")
        return

    success = issue_to_student(
        book,
        reservation["Student"],
        reservation.get("Phone", "")
    )

    if success:
        reservations.pop(queue_index)

        save_records(
            RESERVATIONS_FILE,
            RESERVATION_FIELDS,
            reservations
        )

        print("Reservation fulfilled successfully.")


# -------------------- REPORTS --------------------

def show_reports():
    books = load_records(BOOKS_FILE)
    loans = load_records(LOANS_FILE)

    if not books:
        print("Add books before creating reports.")
        return

    print("\n--- LOW-STOCK REPORT (1 OR FEWER AVAILABLE) ---")
    low_stock_found = False

    for book in books:
        available = available_copies(book, loans)

        if available <= 1:
            print(
                book["Title"],
                "| Available copies:", available
            )
            low_stock_found = True

    if not low_stock_found:
        print("No low-stock books.")

    counts = {}

    for book in books:
        counts[book["ID"]] = 0

    for loan in loans:
        if loan["BookID"] in counts:
            counts[loan["BookID"]] += 1

    sorted_books = books[:]

    for i in range(len(sorted_books)):
        for j in range(i + 1, len(sorted_books)):
            if (counts[sorted_books[j]["ID"]]
                    > counts[sorted_books[i]["ID"]]):
                sorted_books[i], sorted_books[j] = (
                    sorted_books[j], sorted_books[i]
                )

    print("\n--- MOST-ISSUED BOOKS ---")

    for book in sorted_books:
        print(
            book["Title"],
            "| Times issued:", counts[book["ID"]]
        )


# -------------------- MAIN MENU --------------------

def main():
    create_files()

    while True:
        print("\n========== LIBTRACK ==========")
        print("1. Add book")
        print("2. Remove book")
        print("3. View books")
        print("4. Search books")
        print("5. Issue book")
        print("6. View active loans")
        print("7. Return book")
        print("8. Reserve a book")
        print("9. View reservations")
        print("10. Fulfil reservation")
        print("11. Library reports")
        print("12. Exit")

        choice = input("Choose an option (1-12): ").strip()

        if choice == "1":
            add_book()
        elif choice == "2":
            remove_book()
        elif choice == "3":
            view_books()
        elif choice == "4":
            search_books()
        elif choice == "5":
            issue_book()
        elif choice == "6":
            view_active_loans()
        elif choice == "7":
            return_book()
        elif choice == "8":
            reserve_book()
        elif choice == "9":
            view_reservations()
        elif choice == "10":
            fulfil_reservation()
        elif choice == "11":
            show_reports()
        elif choice == "12":
            print("Thank you for using LibTrack.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 12.")


if __name__ == "__main__":
    main()