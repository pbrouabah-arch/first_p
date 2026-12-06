
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import json
import os


# ==============================
# APPLICATION SETTINGS
# ==============================

APP_TITLE = "Student Record Manager"
BG_COLOR = "#111827"
CARD_COLOR = "#1F2937"
ACCENT_COLOR = "#E99A45"
TEXT_COLOR = "#F9FAFB"
SECONDARY_COLOR = "#9CA3AF"

storage_format = "CSV"
students = []


# ==============================
# FILE HANDLING
# ==============================

def get_file_name():
    return "students." + storage_format.lower()


def load_students():
    file_name = get_file_name()

    if not os.path.exists(file_name):
        return []

    try:
        if storage_format == "JSON":
            with open(file_name, "r", encoding="utf-8") as file:
                return json.load(file)

        with open(file_name, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))

    except (OSError, ValueError, csv.Error) as error:
        messagebox.showerror("File Error", str(error))
        return []


def save_students():
    try:
        file_name = get_file_name()

        if storage_format == "JSON":
            with open(file_name, "w", encoding="utf-8") as file:
                json.dump(students, file, indent=4)

        else:
            with open(file_name, "w", newline="", encoding="utf-8") as file:
                fields = ["id", "name", "age", "grade"]
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                writer.writerows(students)

    except (OSError, csv.Error, TypeError) as error:
        messagebox.showerror("Save Error", str(error))


# ==============================
# STUDENT OPERATIONS
# ==============================

def clear_fields():
    id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    grade_entry.delete(0, tk.END)
    student_table.selection_remove(
        student_table.selection()
    )


def get_student_data():
    student_id = id_entry.get().strip()
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    grade = grade_entry.get().strip()

    if not all([student_id, name, age, grade]):
        messagebox.showwarning(
            "Missing Information",
            "Please fill in all fields."
        )
        return None

    try:
        age = int(age)
        grade = float(grade)

        if age <= 0 or not 0 <= grade <= 20:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Information",
            "Age must be positive and grade must be between 0 and 20."
        )
        return None

    return {
        "id": student_id,
        "name": name,
        "age": age,
        "grade": grade
    }


def add_student():
    student = get_student_data()

    if student is None:
        return

    if any(s["id"] == student["id"] for s in students):
        messagebox.showwarning(
            "Duplicate ID",
            "This student ID already exists."
        )
        return

    students.append(student)
    save_students()
    refresh_table()
    clear_fields()

    messagebox.showinfo(
        "Success",
        "Student added successfully!"
    )


def update_student():
    selected = student_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a student first."
        )
        return

    student = get_student_data()

    if student is None:
        return

    for record in students:
        if record["id"] == student["id"] and record is not next(
            (s for s in students if s["id"] == selected[0]),
            None
        ):
            messagebox.showwarning(
                "Duplicate ID",
                "This student ID already belongs to another student."
            )
            return

    selected_id = selected[0]

    for index, record in enumerate(students):
        if record["id"] == selected_id:
            students[index] = student
            break

    save_students()
    refresh_table()
    clear_fields()

    messagebox.showinfo(
        "Success",
        "Student information updated!"
    )


def delete_student():
    selected = student_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a student first."
        )
        return

    student_id = selected[0]

    confirm = messagebox.askyesno(
        "Confirm Deletion",
        "Are you sure you want to delete this student?"
    )

    if confirm:
        students[:] = [
            s for s in students if s["id"] != student_id
        ]

        save_students()
        refresh_table()
        clear_fields()

        messagebox.showinfo(
            "Success",
            "Student deleted successfully!"
        )


def search_student():
    keyword = search_entry.get().strip().lower()

    results = [
        student for student in students
        if keyword in student["id"].lower()
        or keyword in student["name"].lower()
    ]

    refresh_table(results)
    results.sort(key=lambda student: student["name"].lower())


def show_all_students():
    search_entry.delete(0, tk.END)
    refresh_table()


def calculate_average():
    if not students:
        messagebox.showinfo(
            "Class Average",
            "No student records available."
        )
        return

    grades = [float(s["grade"]) for s in students]
    average = sum(grades) / len(grades)

    messagebox.showinfo(
        "Class Average",
        f"Class average: {average:.2f} / 20"
    )


# ==============================
# TABLE MANAGEMENT
# ==============================

def refresh_table(records=None):
    for item in student_table.get_children():
        student_table.delete(item)

    if records is None:
        records = students

    for student in records:
        student_table.insert(
            "",
            tk.END,
            iid=student["id"],
            values=(
                student["id"],
                student["name"],
                student["age"],
                student["grade"]
            )
        )

    student_count_label.config(
        text=f"Total Students: {len(students)}"
    )


def select_student(event):
    selected = student_table.selection()

    if not selected:
        return

    student_id = selected[0]

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student:
        clear_entries_only()

        id_entry.insert(0, student["id"])
        name_entry.insert(0, student["name"])
        age_entry.insert(0, student["age"])
        grade_entry.insert(0, student["grade"])


def clear_entries_only():
    id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    grade_entry.delete(0, tk.END)


def change_storage(event=None):
    global storage_format, students

    new_format = storage_var.get()

    if new_format == storage_format:
        return

    storage_format = new_format
    students = load_students()

    refresh_table()
    clear_fields()


# ==============================
# MAIN WINDOW
# ==============================

root = tk.Tk()
root.title(APP_TITLE)
root.geometry("1050x700")
root.minsize(850, 600)
root.configure(bg=BG_COLOR)


# ==============================
# STYLE
# ==============================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=CARD_COLOR,
    foreground=TEXT_COLOR,
    fieldbackground=CARD_COLOR,
    rowheight=35,
    font=("Arial", 10),
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background="#374151",
    foreground=TEXT_COLOR,
    font=("Arial", 10, "bold"),
    relief="flat"
)

style.map(
    "Treeview",
    background=[("selected", "#9A642F")],
    foreground=[("selected", "#FFFFFF")]
)

style.configure(
    "TCombobox",
    fieldbackground=CARD_COLOR,
    background=CARD_COLOR,
    foreground=TEXT_COLOR
)


# ==============================
# HEADER
# ==============================

header = tk.Frame(root, bg=BG_COLOR)
header.pack(fill="x", padx=30, pady=(25, 15))

title = tk.Label(
    header,
    text="STUDENT RECORD MANAGER",
    bg=BG_COLOR,
    fg=TEXT_COLOR,
    font=("Arial", 23, "bold")
)
title.pack(anchor="w")

subtitle = tk.Label(
    header,
    text="A simple and organized way to manage academic records.",
    bg=BG_COLOR,
    fg=SECONDARY_COLOR,
    font=("Arial", 10)
)
subtitle.pack(anchor="w", pady=(5, 0))


# ==============================
# DASHBOARD
# ==============================

dashboard = tk.Frame(root, bg=BG_COLOR)
dashboard.pack(fill="x", padx=30, pady=10)

student_count_label = tk.Label(
    dashboard,
    text="Total Students: 0",
    bg=CARD_COLOR,
    fg=TEXT_COLOR,
    font=("Arial", 12, "bold"),
    padx=20,
    pady=15
)
student_count_label.pack(side="left", fill="x", expand=True, padx=(0, 10))

average_button = tk.Button(
    dashboard,
    text="Calculate Average",
    command=calculate_average,
    bg=ACCENT_COLOR,
    fg="#111827",
    activebackground="#D88735",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=20,
    pady=12,
    cursor="hand2"
)
average_button.pack(side="right")


# ==============================
# INPUT FORM
# ==============================

form = tk.Frame(root, bg=CARD_COLOR)
form.pack(fill="x", padx=30, pady=10)

form_title = tk.Label(
    form,
    text="STUDENT INFORMATION",
    bg=CARD_COLOR,
    fg=ACCENT_COLOR,
    font=("Arial", 12, "bold")
)
form_title.grid(row=0, column=0, columnspan=4, sticky="w", padx=20, pady=15)


def create_field(parent, label_text, row, column):
    label = tk.Label(
        parent,
        text=label_text,
        bg=CARD_COLOR,
        fg=TEXT_COLOR,
        font=("Arial", 10)
    )
    label.grid(row=row, column=column, sticky="w", padx=20)

    entry = tk.Entry(
        parent,
        bg="#374151",
        fg=TEXT_COLOR,
        insertbackground="white",
        relief="flat",
        font=("Arial", 11),
        width=23
    )
    entry.grid(
        row=row + 1,
        column=column,
        sticky="ew",
        padx=20,
        pady=(7, 15),
        ipady=8
    )

    return entry


id_entry = create_field(form, "Student ID", 1, 0)
name_entry = create_field(form, "Full Name", 1, 1)
age_entry = create_field(form, "Age", 3, 0)
grade_entry = create_field(form, "Grade / 20", 3, 1)


# ==============================
# ACTION BUTTONS
# ==============================

actions = tk.Frame(form, bg=CARD_COLOR)
actions.grid(
    row=1,
    column=2,
    rowspan=3,
    columnspan=2,
    padx=15,
    pady=10
)


def create_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="#FFFFFF",
        activebackground=color,
        activeforeground="#FFFFFF",
        font=("Arial", 10, "bold"),
        relief="flat",
        width=15,
        pady=9,
        cursor="hand2"
    )


create_button(
    actions, "ADD STUDENT", add_student, "#287A59"
).pack(pady=5)

create_button(
    actions, "UPDATE", update_student, "#3B6E9E"
).pack(pady=5)

create_button(
    actions, "DELETE", delete_student, "#A94343"
).pack(pady=5)

create_button(
    actions, "CLEAR FORM", clear_fields, "#4B5563"
).pack(pady=5)


# ==============================
# SEARCH SECTION
# ==============================

search_frame = tk.Frame(root, bg=BG_COLOR)
search_frame.pack(fill="x", padx=30, pady=15)

search_entry = tk.Entry(
    search_frame,
    bg=CARD_COLOR,
    fg=TEXT_COLOR,
    insertbackground="white",
    relief="flat",
    font=("Arial", 11)
)
search_entry.pack(side="left", fill="x", expand=True, ipady=9)

search_button = create_button(
    search_frame, "SEARCH", search_student, "#9A642F"
)
search_button.pack(side="left", padx=8)

show_button = create_button(
    search_frame, "SHOW ALL", show_all_students, "#4B5563"
)
show_button.pack(side="left")


# ==============================
# STORAGE FORMAT
# ==============================

storage_frame = tk.Frame(root, bg=BG_COLOR)
storage_frame.pack(fill="x", padx=30, pady=(0, 10))

storage_label = tk.Label(
    storage_frame,
    text="Storage Format:",
    bg=BG_COLOR,
    fg=TEXT_COLOR,
    font=("Arial", 10)
)
storage_label.pack(side="left", padx=(0, 10))

storage_var = tk.StringVar(value="CSV")

storage_menu = ttk.Combobox(
    storage_frame,
    textvariable=storage_var,
    values=["CSV", "JSON"],
    state="readonly",
    width=10
)
storage_menu.pack(side="left")
storage_menu.bind("<<ComboboxSelected>>", change_storage)


# ==============================
# STUDENT TABLE
# ==============================

table_frame = tk.Frame(root, bg=BG_COLOR)
table_frame.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=(5, 25)
)

columns = ("id", "name", "age", "grade")

student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

student_table.heading("id", text="STUDENT ID")
student_table.heading("name", text="FULL NAME")
student_table.heading("age", text="AGE")
student_table.heading("grade", text="GRADE")

student_table.column("id", width=130, anchor="center")
student_table.column("name", width=300)
student_table.column("age", width=100, anchor="center")
student_table.column("grade", width=130, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=student_table.yview
)

student_table.configure(yscrollcommand=scrollbar.set)

student_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

student_table.bind("<<TreeviewSelect>>", select_student)


# ==============================
# START APPLICATION
# ==============================

students = load_students()
refresh_table()

root.mainloop()
