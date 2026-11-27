"""Scholarship Eligibility Screening System (SESS)

A Python-based application designed to screen student scholarship
applications using predefined eligibility rules. The system validates
student records, determines eligibility, calculates scores, ranks
applicants and generates consolidated screening reports using Tkinter
and JSON.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "Data")

if not os.path.exists(DATA):
    os.mkdir(DATA)

FILE = os.path.join(DATA, "students.json")

def check_academic_eligibility(student):
    return student["cgpa"] >= 7

def check_attendance_eligibility(student):
    return student["attendance"] >= 75

def check_income_eligibility(student):
    return student["income"] <= 500000

def check_backlog_eligibility(student):
    return student["backlogs"] <= 1

def check_enrollment(student):
    return student["enrollment"] == "Active"

def additional_conditions(student):
    return {
        "Merit": student["cgpa"] >= 8.5,
        "High Attendance": student["attendance"] >= 90,
        "Extracurricular": student["extracurricular"] == "Yes",
        "Special Consideration": student["first_generation"] == "Yes"
        or student["disability"] == "Yes"
    }

def validate_student(student):
    if not student["id"] or not student["name"]:
        return False
    if not student["programme"] or student["semester"] < 1:
        return False
    if not 0 <= student["cgpa"] <= 10:
        return False
    if not 0 <= student["attendance"] <= 100:
        return False
    if not 0 <= student["income"] < float("inf"):
        return False
    if student["backlogs"] < 0:
        return False
    if not student["category"]:
        return False
    if student["enrollment"] not in ("Active", "Inactive"):
        return False
    fields = ("extracurricular", "first_generation",
              "disability", "previous_scholarship")
    for field in fields:
        if student[field] not in ("Yes", "No"):
            return False
    return True

def calculate_eligibility(student):
    academic = check_academic_eligibility(student)
    attendance = check_attendance_eligibility(student)
    income = check_income_eligibility(student)
    backlog = check_backlog_eligibility(student)
    enrollment = check_enrollment(student)

    if academic and attendance and income and backlog and enrollment:
        if student["cgpa"] >= 8.5 and student["attendance"] >= 85:
            return "Highly Eligible"
        else:
            return "Eligible"

    elif 6.75 <= student["cgpa"] < 7:
        if attendance and income and backlog and enrollment:
            return "Conditionally Eligible"

    return "Not Eligible"

def calculate_score(student):
    academic = student["cgpa"] * 4
    attendance = student["attendance"] * 0.2
    income = 20 * (1 - student["income"] / 500000)

    if income < 0:
        income = 0

    if student["backlogs"] == 0:
        backlog = 10
    elif student["backlogs"] == 1:
        backlog = 5
    else:
        backlog = 0

    additional = 0

    for condition in additional_conditions(student).values():
        if condition:
            additional += 2.5

    return round(academic + attendance + income + backlog + additional, 2)

def generate_explanation(student):
    conditions = {
        "Academic Requirement": check_academic_eligibility(student),
        "Attendance Requirement": check_attendance_eligibility(student),
        "Income Requirement": check_income_eligibility(student),
        "Backlog Requirement": check_backlog_eligibility(student),
        "Enrollment Requirement": check_enrollment(student)
    }

    result = []

    for condition, value in conditions.items():
        if value:
            result.append(condition + ": PASS")
        else:
            result.append(condition + ": FAIL")

    result.append("\nAdditional Considerations:")

    for condition, value in additional_conditions(student).items():
        if value:
            result.append(condition + ": Yes")
        else:
            result.append(condition + ": No")

    status = calculate_eligibility(student)

    if status == "Conditionally Eligible":
        result.append("\nReason: CGPA is marginally below 7.00.")
    elif status == "Not Eligible":
        result.append("\nReason: Mandatory conditions are not satisfied.")
    elif status == "Highly Eligible":
        result.append("\nReason: All mandatory and high eligibility conditions are satisfied.")
    else:
        result.append("\nReason: All mandatory conditions are satisfied.")

    return "\n".join(result)

class ScholarshipSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("ScholarDesk - Scholarship Eligibility System")
        self.root.geometry("1200x750")
        self.root.minsize(1050, 650)
        self.root.configure(bg="#edf2f7")

        self.students = []
        self.load_students()

        self.fields = [
            ("id", "Student ID"),
            ("name", "Student Name"),
            ("programme", "Programme"),
            ("semester", "Semester"),
            ("cgpa", "CGPA"),
            ("attendance", "Attendance (%)"),
            ("income", "Annual Family Income"),
            ("backlogs", "Academic Backlogs"),
            ("category", "Category"),
            ("extracurricular", "Extracurricular Achievement"),
            ("first_generation", "First Generation Learner"),
            ("disability", "Disability Status"),
            ("previous_scholarship", "Previous Scholarship"),
            ("enrollment", "Enrollment Status")
        ]

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Arial", 10))
        style.configure("Treeview.Heading",
                        background="#dbe7f3",
                        foreground="#203864",
                        font=("Arial", 10, "bold"))

        self.create_layout()
        self.dashboard()

    def load_students(self):
        if os.path.exists(FILE):
            try:
                with open(FILE, "r", encoding="utf-8") as f:
                    self.students = json.load(f)
            except (ValueError, OSError):
                messagebox.showerror("Error", "Unable to read student data.")
                self.root.destroy()
                raise SystemExit
        else:
            self.save_students()

    def save_students(self):
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(self.students, f, indent=4)

    def create_layout(self):
        header = tk.Frame(self.root, bg="#203864", height=85)
        header.pack(fill="x")

        tk.Label(header, text="ScholarDesk",
                 font=("Arial", 27, "bold"),
                 bg="#203864", fg="white").pack(pady=(10, 0))

        tk.Label(header,
                 text="Scholarship Eligibility Screening System",
                 font=("Arial", 12),
                 bg="#203864", fg="#dbe7f3").pack(pady=(0, 12))

        body = tk.Frame(self.root, bg="#edf2f7")
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg="#304c78", width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="MAIN MENU",
                 bg="#304c78", fg="white",
                 font=("Arial", 13, "bold")).pack(pady=18)

        buttons = [
            ("Dashboard", self.dashboard),
            ("Add Application", self.add_student),
            ("View Applications", self.display_students),
            ("Search Student", self.search_student),
            ("Screen Individual", self.screen_individual),
            ("Screen All Students", self.screen_all),
            ("Eligible Students", self.eligible_students),
            ("Highly Eligible", self.highly_eligible),
            ("Applicant Ranking", self.ranking),
            ("Generate Report", self.generate_report),
            ("Exit", self.exit_program)
        ]

        for text, command in buttons:
            tk.Button(sidebar, text=text,
                      command=command,
                      font=("Arial", 11),
                      bg="#304c78", fg="white",
                      activebackground="#5278a5",
                      activeforeground="white",
                      relief="flat",
                      anchor="w",
                      padx=15,
                      cursor="hand2").pack(fill="x", ipady=8)

        self.page = tk.Frame(body, bg="#edf2f7")
        self.page.pack(side="left", fill="both",
                       expand=True, padx=18, pady=15)

        self.footer = tk.Label(self.root,
                               bg="#203864", fg="white",
                               font=("Arial", 10))
        self.footer.pack(fill="x", ipady=7)

        self.update_time()

    def update_time(self):
        now = datetime.now()
        self.footer.config(
            text="ScholarDesk  |  " + now.strftime("%d-%m-%Y  %I:%M:%S %p")
        )
        self.root.after(1000, self.update_time)

    def clear_page(self):
        for widget in self.page.winfo_children():
            widget.destroy()

    def heading(self, text):
        tk.Label(self.page, text=text,
                 bg="#edf2f7", fg="#203864",
                 font=("Arial", 21, "bold")).pack(anchor="w", pady=(0, 15))

    def button(self, parent, text, command, colour="#365b91"):
        tk.Button(parent, text=text, command=command,
                  bg=colour, fg="white",
                  font=("Arial", 10, "bold"),
                  relief="flat", padx=14,
                  pady=7, cursor="hand2").pack(side="left", padx=5, pady=5)

    def summary(self):
        result = {
            "Highly Eligible": 0,
            "Eligible": 0,
            "Conditionally Eligible": 0,
            "Not Eligible": 0
        }

        for student in self.students:
            status = calculate_eligibility(student)
            result[status] += 1

        return result

    def dashboard(self):
        self.clear_page()
        self.heading("Scholarship Dashboard")

        summary = self.summary()

        cards = [
            ("Total Applications", len(self.students), "#365b91"),
            ("Highly Eligible", summary["Highly Eligible"], "#27864b"),
            ("Eligible", summary["Eligible"], "#258c9c"),
            ("Conditionally Eligible", summary["Conditionally Eligible"], "#d49328"),
            ("Not Eligible", summary["Not Eligible"], "#bd4545")
        ]

        card_frame = tk.Frame(self.page, bg="#edf2f7")
        card_frame.pack(fill="x", pady=8)

        for i, (title, count, colour) in enumerate(cards):
            card = tk.Frame(card_frame, bg=colour)
            card.grid(row=i // 3, column=i % 3,
                      padx=7, pady=7, sticky="nsew")

            tk.Label(card, text=title,
                     bg=colour, fg="white",
                     font=("Arial", 11, "bold")).pack(pady=(15, 4))

            tk.Label(card, text=count,
                     bg=colour, fg="white",
                     font=("Arial", 29, "bold")).pack(pady=(0, 15))

        for i in range(3):
            card_frame.columnconfigure(i, weight=1)

        tk.Label(self.page, text="Student Applications",
                 font=("Arial", 15, "bold"),
                 bg="#edf2f7", fg="#203864").pack(anchor="w", pady=12)

        self.create_table(self.students)

    def create_table(self, students):
        frame = tk.Frame(self.page, bg="white")
        frame.pack(fill="both", expand=True)

        columns = ("ID", "Name", "Programme", "CGPA",
                   "Attendance", "Eligibility", "Score")

        self.tree = ttk.Treeview(frame, columns=columns,
                                 show="headings")

        widths = (90, 140, 85, 65, 90, 160, 65)

        for i, column in enumerate(columns):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=widths[i], anchor="center")

        scroll = ttk.Scrollbar(frame, orient="vertical",
                               command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.tree.tag_configure("Highly Eligible", background="#d9f2df")
        self.tree.tag_configure("Eligible", background="#e1f1fa")
        self.tree.tag_configure("Conditionally Eligible", background="#fff0cc")
        self.tree.tag_configure("Not Eligible", background="#fbe0e0")

        for student in students:
            status = calculate_eligibility(student)

            self.tree.insert("", "end", values=(
                student["id"],
                student["name"],
                student["programme"],
                student["cgpa"],
                str(student["attendance"]) + "%",
                status,
                calculate_score(student)
            ), tags=(status,))

        self.tree.bind("<Double-1>", lambda event: self.view_details())

    def add_student(self):
        self.student_form()

    def student_form(self, old=None):
        win = tk.Toplevel(self.root)
        win.title("Student Application")
        win.geometry("780x550")
        win.configure(bg="#edf2f7")
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Scholarship Application Form",
                 font=("Arial", 20, "bold"),
                 bg="#edf2f7", fg="#203864").pack(pady=18)

        form = tk.Frame(win, bg="#edf2f7")
        form.pack(padx=15, pady=10)

        entries = {}

        yes_no = ("extracurricular", "first_generation",
                  "disability", "previous_scholarship")

        for i, (key, label) in enumerate(self.fields):
            row = i // 2
            col = (i % 2) * 2

            tk.Label(form, text=label,
                     bg="#edf2f7",
                     font=("Arial", 10)).grid(
                         row=row, column=col,
                         sticky="w", padx=6, pady=12)

            if key in yes_no:
                entry = ttk.Combobox(form, values=("Yes", "No"),
                                     state="readonly", width=17)
                entry.set("No")

            elif key == "enrollment":
                entry = ttk.Combobox(form,
                                     values=("Active", "Inactive"),
                                     state="readonly", width=17)
                entry.set("Active")

            elif key == "category":
                entry = ttk.Combobox(form,
                                     values=("General", "SC", "ST",
                                             "OBC", "EWS", "Other"),
                                     state="readonly", width=17)
                entry.set("General")

            else:
                entry = ttk.Entry(form, width=20)

            entry.grid(row=row, column=col + 1, padx=6, pady=12)

            if old:
                if isinstance(entry, ttk.Combobox):
                    entry.set(old[key])
                else:
                    entry.insert(0, str(old[key]))

                if key == "id":
                    entry.configure(state="readonly")

            entries[key] = entry

        def save():
            try:
                student = {}

                for key, entry in entries.items():
                    student[key] = entry.get().strip()

                student["id"] = student["id"].upper()
                student["name"] = student["name"].title()
                student["semester"] = int(student["semester"])
                student["cgpa"] = float(student["cgpa"])
                student["attendance"] = float(student["attendance"])
                student["income"] = float(student["income"])
                student["backlogs"] = int(student["backlogs"])

                if not validate_student(student):
                    messagebox.showerror("Error", "Invalid student information.",
                                         parent=win)
                    return

                if old is None:
                    for s in self.students:
                        if s["id"] == student["id"]:
                            messagebox.showerror("Error",
                                                 "Student ID already exists.",
                                                 parent=win)
                            return

                    self.students.append(student)

                else:
                    index = self.students.index(old)
                    self.students[index] = student

                self.save_students()

                messagebox.showinfo("Success",
                                    "Application saved successfully.",
                                    parent=win)
                win.destroy()
                self.display_students()

            except ValueError:
                messagebox.showerror("Error",
                                     "Enter valid numerical values.",
                                     parent=win)

        bar = tk.Frame(win, bg="#edf2f7")
        bar.pack(pady=15)

        self.button(bar, "Save Application", save, "#27864b")
        self.button(bar, "Cancel", win.destroy, "#bd4545")

    def selected_student(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Warning", "Select a student first.")
            return None

        ident = self.tree.item(selected[0], "values")[0]

        for student in self.students:
            if student["id"] == ident:
                return student

        return None

    def display_students(self):
        self.clear_page()
        self.heading("All Student Applications")
        self.create_table(self.students)

        bar = tk.Frame(self.page, bg="#edf2f7")
        bar.pack(pady=10)

        self.button(bar, "Add Student", self.add_student)
        self.button(bar, "View Details", self.view_details)
        self.button(bar, "Edit Student", self.edit_student)
        self.button(bar, "Delete Student", self.delete_student, "#bd4545")

    def view_details(self):
        student = self.selected_student()

        if student is None:
            return

        win = tk.Toplevel(self.root)
        win.title("Student Details")
        win.geometry("500x650")
        win.configure(bg="#edf2f7")

        tk.Label(win, text=student["name"],
                 bg="#edf2f7", fg="#203864",
                 font=("Arial", 20, "bold")).pack(pady=15)

        frame = tk.Frame(win, bg="#edf2f7")
        frame.pack(padx=20, pady=5)

        for i, (key, label) in enumerate(self.fields):
            tk.Label(frame, text=label + ":",
                     bg="#edf2f7",
                     font=("Arial", 10, "bold")).grid(
                         row=i, column=0, sticky="w", pady=6)

            tk.Label(frame, text=student[key],
                     bg="#edf2f7",
                     font=("Arial", 10)).grid(
                         row=i, column=1, sticky="w", padx=15)

        tk.Label(win,
                 text="Eligibility: " + calculate_eligibility(student),
                 bg="#edf2f7", fg="#203864",
                 font=("Arial", 13, "bold")).pack(pady=12)

        tk.Label(win,
                 text="Score: " + str(calculate_score(student)) + "/100",
                 bg="#edf2f7",
                 font=("Arial", 12)).pack()

    def edit_student(self):
        student = self.selected_student()

        if student:
            self.student_form(student)

    def delete_student(self):
        student = self.selected_student()

        if student:
            answer = messagebox.askyesno(
                "Confirm Delete",
                "Delete the application of " + student["name"] + "?"
            )

            if answer:
                self.students.remove(student)
                self.save_students()
                self.display_students()

    def search_student(self):
        self.clear_page()
        self.heading("Search Student")

        frame = tk.Frame(self.page, bg="#edf2f7")
        frame.pack(fill="x", pady=10)

        tk.Label(frame, text="Student ID or Name:",
                 bg="#edf2f7",
                 font=("Arial", 11)).pack(side="left", padx=5)

        entry = ttk.Entry(frame, width=30)
        entry.pack(side="left", padx=5)

        def search():
            value = entry.get().strip().lower()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for s in self.students:
                if value in s["id"].lower() or value in s["name"].lower():
                    status = calculate_eligibility(s)

                    self.tree.insert("", "end", values=(
                        s["id"], s["name"], s["programme"],
                        s["cgpa"], str(s["attendance"]) + "%",
                        status, calculate_score(s)
                    ), tags=(status,))

            if not self.tree.get_children():
                messagebox.showinfo("Search", "No matching student found.")

        self.button(frame, "Search", search)
        self.create_table(self.students)

        entry.bind("<Return>", lambda event: search())

        bar = tk.Frame(self.page, bg="#edf2f7")
        bar.pack(pady=10)

        self.button(bar, "View Details", self.view_details)

    def screen_individual(self):
        self.clear_page()
        self.heading("Individual Scholarship Screening")
        self.create_table(self.students)

        bar = tk.Frame(self.page, bg="#edf2f7")
        bar.pack(pady=10)

        self.button(bar, "Screen Selected Student", self.screen_result)

    def screen_result(self):
        student = self.selected_student()

        if student is None:
            return

        win = tk.Toplevel(self.root)
        win.title("Scholarship Screening Result")
        win.geometry("580x570")
        win.configure(bg="#edf2f7")

        status = calculate_eligibility(student)

        colours = {
            "Highly Eligible": "#27864b",
            "Eligible": "#258c9c",
            "Conditionally Eligible": "#d49328",
            "Not Eligible": "#bd4545"
        }

        tk.Label(win, text=student["name"],
                 bg="#edf2f7",
                 font=("Arial", 21, "bold")).pack(pady=12)

        tk.Label(win, text=status,
                 bg=colours[status], fg="white",
                 font=("Arial", 16, "bold")).pack(fill="x", ipady=10)

        tk.Label(win,
                 text="Eligibility Score: " + str(calculate_score(student)) + "/100",
                 bg="#edf2f7",
                 font=("Arial", 14, "bold")).pack(pady=12)

        result = tk.Text(win, font=("Arial", 11),
                         bg="white", wrap="word",
                         padx=15, pady=12)

        result.pack(fill="both", expand=True, padx=15, pady=10)
        result.insert("1.0", generate_explanation(student))
        result.configure(state="disabled")

    def screen_all(self):
        self.clear_page()
        self.heading("All Scholarship Screening Results")
        self.create_table(self.students)

        bar = tk.Frame(self.page, bg="#edf2f7")
        bar.pack(pady=10)

        self.button(bar, "View Explanation", self.screen_result)

    def eligible_students(self):
        self.clear_page()
        self.heading("Eligible Students")

        eligible = []

        for s in self.students:
            if calculate_eligibility(s) in ("Eligible", "Highly Eligible"):
                eligible.append(s)

        self.create_table(eligible)

    def highly_eligible(self):
        self.clear_page()
        self.heading("Highly Eligible Students")

        eligible = []

        for s in self.students:
            if calculate_eligibility(s) == "Highly Eligible":
                eligible.append(s)

        self.create_table(eligible)

    def ranked_students(self):
        eligible = []

        for s in self.students:
            if calculate_eligibility(s) in ("Eligible", "Highly Eligible"):
                eligible.append(s)

        eligible.sort(key=lambda s: calculate_score(s), reverse=True)

        return eligible

    def ranking(self):
        self.clear_page()
        self.heading("Scholarship Applicant Ranking")

        columns = ("Rank", "ID", "Name", "Eligibility", "Score")

        tree = ttk.Treeview(self.page,
                            columns=columns, show="headings")

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")

        rank = 1

        for s in self.ranked_students():
            tree.insert("", "end", values=(
                rank, s["id"], s["name"],
                calculate_eligibility(s), calculate_score(s)
            ))
            rank += 1

        tree.pack(fill="both", expand=True)

    def generate_report(self):
        if not self.students:
            messagebox.showwarning("Warning", "No applications available.")
            return

        now = datetime.now()

        path = filedialog.asksaveasfilename(
            title="Save Scholarship Report",
            defaultextension=".txt",
            initialfile="Scholarship_Report_" + now.strftime("%Y%m%d_%H%M%S"),
            filetypes=[("Text File", "*.txt")]
        )

        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("SCHOLARDESK\n")
                f.write("SCHOLARSHIP ELIGIBILITY SCREENING REPORT\n")
                f.write("=" * 60 + "\n")

                f.write("Date: " + now.strftime("%d-%m-%Y") + "\n")
                f.write("Time: " + now.strftime("%I:%M:%S %p") + "\n")
                f.write("Total Applications: " + str(len(self.students)) + "\n")

                f.write("\nSCHOLARSHIP SUMMARY\n")

                for status, count in self.summary().items():
                    f.write(status + ": " + str(count) + "\n")

                for s in self.students:
                    f.write("\n" + "-" * 60 + "\n")
                    f.write("Student ID: " + s["id"] + "\n")
                    f.write("Name: " + s["name"] + "\n")
                    f.write("Eligibility: " + calculate_eligibility(s) + "\n")
                    f.write("Score: " + str(calculate_score(s)) + "/100\n")
                    f.write(generate_explanation(s) + "\n")

                f.write("\nSCHOLARSHIP APPLICANT RANKING\n")

                rank = 1

                for s in self.ranked_students():
                    f.write(str(rank) + ". " + s["name"] +
                            " | Score: " + str(calculate_score(s)) + "\n")
                    rank += 1

            messagebox.showinfo("Success", "Report generated successfully.")

        except OSError as e:
            messagebox.showerror("Error", str(e))

    def exit_program(self):
        if messagebox.askyesno("Exit", "Do you want to exit ScholarDesk?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    ScholarshipSystem(root)
    root.mainloop()