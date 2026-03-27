import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from datetime import date

# ---------------- DATABASE ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="rakii@2429",
    database="library"
)

cursor = db.cursor(buffered=True)

# ---------------- FINE ----------------
def calculate_fine(issue_date):

    today = date.today()

    days = (today - issue_date).days

    if days > 7:
        return (days-7)*5
    else:
        return 0


# ---------------- LOGIN ----------------
def login_check():

    cursor.execute(
        "SELECT * FROM admin WHERE username=%s AND password=%s",
        (user.get(), password.get())
    )

    if cursor.fetchone():
        login.destroy()
        dashboard()

    else:
        messagebox.showerror("Error","Invalid Login")


# ---------------- DASHBOARD ----------------

bg_color = "#0f172a"
btn_color = "#14b8a6"
text_color = "white"
entry_bg = "#e5e7eb"


def dashboard():

    dash = tk.Tk()
    dash.title("Library Dashboard")
    dash.geometry("400x450")
    dash.config(bg=bg_color)

    tk.Label(
        dash,
        text="LIBRARY MANAGEMENT SYSTEM",
        font=("Arial",16,"bold"),
        bg=bg_color,
        fg=text_color
    ).pack(pady=40)

    tk.Button(dash,text="Add Book",
              width=30,bg=btn_color,fg="white",
              command=add_book_window).pack(pady=15)

    tk.Button(dash,text="View Books",
              width=30,bg=btn_color,fg="white",
              command=view_books).pack(pady=15)

    tk.Button(dash,text="Search Book",
              width=30,bg=btn_color,fg="white",
              command=search_book_window).pack(pady=15)

    tk.Button(dash,text="Issue Book",
              width=30,bg=btn_color,fg="white",
              command=issue_book_window).pack(pady=15)

    tk.Button(dash,text="Return Book",
              width=30,bg=btn_color,fg="white",
              command=return_book_window).pack(pady=15)

    dash.mainloop()



# ---------------- ADD BOOK ----------------
def add_book():

    cursor.execute(
        "INSERT INTO books VALUES(%s,%s,%s,%s)",
        (
            book_id.get(),
            title.get(),
            author.get(),
            quantity.get()
        )
    )

    db.commit()

    messagebox.showinfo("Success","Book Added")


def add_book_window():

    global book_id,title,author,quantity

    win = tk.Toplevel()
    win.title("Add Book")
    win.geometry("300x300")
    win.config(bg=bg_color)

    tk.Label(win,text="Book ID",bg=bg_color,fg=text_color).pack()
    book_id = tk.Entry(win,bg=entry_bg)
    book_id.pack()

    tk.Label(win,text="Title",bg=bg_color,fg=text_color).pack()
    title = tk.Entry(win,bg=entry_bg)
    title.pack()

    tk.Label(win,text="Author",bg=bg_color,fg=text_color).pack()
    author = tk.Entry(win,bg=entry_bg)
    author.pack()

    tk.Label(win,text="Quantity",bg=bg_color,fg=text_color).pack()
    quantity = tk.Entry(win,bg=entry_bg)
    quantity.pack()

    tk.Button(win,text="Add",
              bg=btn_color,fg="white",
              command=add_book).pack(pady=10)


# ---------------- VIEW BOOKS ----------------
def view_books():

    win = tk.Toplevel()
    win.title("View Books")
    win.geometry("500x300")

    tree = ttk.Treeview(
        win,
        columns=("ID","Title","Author","Qty"),
        show="headings"
    )

    tree.heading("ID",text="Book ID")
    tree.heading("Title",text="Title")
    tree.heading("Author",text="Author")
    tree.heading("Qty",text="Quantity")

    tree.pack(fill="both",expand=True)

    cursor.execute("SELECT * FROM books")

    for row in cursor.fetchall():
        tree.insert("",tk.END,values=row)


# ---------------- SEARCH BOOK ----------------
def search_book():

    tree.delete(*tree.get_children())

    cursor.execute(
        "SELECT * FROM books WHERE title LIKE %s",
        ("%"+search_title.get()+"%",)
    )

    for row in cursor.fetchall():
        tree.insert("",tk.END,values=row)


def search_book_window():

    global search_title,tree

    win = tk.Toplevel()
    win.title("Search Book")

    tk.Label(win,text="Enter Title").pack()

    search_title = tk.Entry(win)
    search_title.pack()

    tk.Button(win,text="Search",
              command=search_book).pack()

    tree = ttk.Treeview(
        win,
        columns=("ID","Title","Author","Qty"),
        show="headings"
    )

    tree.heading("ID",text="Book ID")
    tree.heading("Title",text="Title")
    tree.heading("Author",text="Author")
    tree.heading("Qty",text="Quantity")

    tree.pack(fill="both",expand=True)


# ---------------- ISSUE BOOK ----------------
def issue_book():

    cursor.execute(
        "SELECT quantity FROM books WHERE book_id=%s",
        (issue_book_id.get(),)
    )

    result = cursor.fetchone()

    if result and result[0] > 0:

        cursor.execute(
            """INSERT INTO issue_books
            (book_id,student_id,issue_date)
            VALUES(%s,%s,CURDATE())""",
            (
                issue_book_id.get(),
                issue_student_id.get()
            )
        )

        cursor.execute(
            """UPDATE books
            SET quantity=quantity-1
            WHERE book_id=%s""",
            (issue_book_id.get(),)
        )

        db.commit()

        messagebox.showinfo("Success","Book Issued")

    else:
        messagebox.showerror("Error","Book Not Available")


def issue_book_window():

    global issue_book_id,issue_student_id

    win = tk.Toplevel()
    win.title("Issue Book")

    tk.Label(win,text="Book ID").pack()
    issue_book_id = tk.Entry(win)
    issue_book_id.pack()

    tk.Label(win,text="Student ID").pack()
    issue_student_id = tk.Entry(win)
    issue_student_id.pack()

    tk.Button(win,text="Issue",
              command=issue_book).pack(pady=10)


# ---------------- RETURN BOOK ----------------
def return_book():

    cursor.execute(
        """SELECT issue_date
        FROM issue_books
        WHERE book_id=%s
        AND student_id=%s
        AND return_date IS NULL""",

        (
            issue_book_id.get(),
            issue_student_id.get()
        )
    )

    result = cursor.fetchone()

    if result:

        fine = calculate_fine(result[0])

        cursor.execute(
            """UPDATE issue_books
            SET return_date=CURDATE(),
            fine=%s
            WHERE book_id=%s
            AND student_id=%s
            AND return_date IS NULL""",

            (
                fine,
                issue_book_id.get(),
                issue_student_id.get()
            )
        )

        cursor.execute(
            """UPDATE books
            SET quantity=quantity+1
            WHERE book_id=%s""",

            (issue_book_id.get(),)
        )

        db.commit()

        messagebox.showinfo(
            "Returned",
            f"Book Returned\nFine ₹{fine}"
        )

    else:
        messagebox.showerror("Error","Record Not Found")


def return_book_window():

    global issue_book_id,issue_student_id

    win = tk.Toplevel()
    win.title("Return Book")

    tk.Label(win,text="Book ID").pack()
    issue_book_id = tk.Entry(win)
    issue_book_id.pack()

    tk.Label(win,text="Student ID").pack()
    issue_student_id = tk.Entry(win)
    issue_student_id.pack()

    tk.Button(win,text="Return",
              command=return_book).pack(pady=10)


# ---------------- LOGIN WINDOW ----------------
login = tk.Tk()
login.title("Login")
login.geometry("300x200")
login.config(bg=bg_color)


tk.Label(login,text="Username",bg=bg_color,fg=text_color).pack()
user = tk.Entry(login,bg=entry_bg)
user.pack()

tk.Label(login,text="Password",bg=bg_color,fg=text_color).pack()
password = tk.Entry(login,show="*",bg=entry_bg)
password.pack()

tk.Button(
    login,
    text="Login",
    bg=btn_color, fg="white",
    command=login_check).pack(pady=10)

login.mainloop()