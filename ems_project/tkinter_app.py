import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

# 1. Initialize Django so Tkinter can use the ORM
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ems_project.settings")

import django
django.setup()

from employees.models import Employee


class EmployeeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("680x440")

        # Persistent session filter state
        self.selected_dept = "All"

        self._build_menu()
        self._build_ui()
        self.refresh_employees()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Add Employee (Popup)", command=self.open_add_modal)
        file_menu.add_command(label="Refresh List", command=self.refresh_employees)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        filter_menu = tk.Menu(menubar, tearoff=0)
        for dept in ["All", "General", "Engineering", "HR", "Finance"]:
            # lambda captures current dept value cleanly
            filter_menu.add_command(
                label=dept,
                command=lambda d=dept: self.set_department_filter(d),
            )

        menubar.add_cascade(label="File", menu=file_menu)
        menubar.add_cascade(label="Department Filter", menu=filter_menu)
        self.root.config(menu=menubar)

    def _build_ui(self):
        form_frame = tk.LabelFrame(self.root, text="Add New Employee", padx=10, pady=10)
        form_frame.pack(fill="x", padx=12, pady=8)

        tk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.name_entry = tk.Entry(form_frame, width=24)
        self.name_entry.grid(row=0, column=1, padx=4, pady=4)

        tk.Label(form_frame, text="Position:").grid(row=0, column=2, sticky="w", padx=4, pady=4)
        self.position_entry = tk.Entry(form_frame, width=24)
        self.position_entry.grid(row=0, column=3, padx=4, pady=4)

        tk.Label(form_frame, text="Department:").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.dept_entry = tk.Entry(form_frame, width=24)
        self.dept_entry.insert(0, "General")
        self.dept_entry.grid(row=1, column=1, padx=4, pady=4)

        add_btn = tk.Button(form_frame, text="Add Employee", command=self.add_employee)
        add_btn.grid(row=1, column=2, padx=4, pady=4)

        clear_btn = tk.Button(form_frame, text="Clear", command=self.clear_inputs)
        clear_btn.grid(row=1, column=3, sticky="w", padx=4, pady=4)

        # Status / filter bar
        self.status_label = tk.Label(self.root, text="Filter: All", anchor="w")
        self.status_label.pack(fill="x", padx=14)

        # Table to view records
        columns = ("id", "name", "position", "department", "date_hired")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=11)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("position", text="Position")
        self.tree.heading("department", text="Department")
        self.tree.heading("date_hired", text="Date Hired")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=160)
        self.tree.column("position", width=160)
        self.tree.column("department", width=120)
        self.tree.column("date_hired", width=160)

        self.tree.pack(fill="both", expand=True, padx=12, pady=8)

        # Action bar for selected row
        action_frame = tk.Frame(self.root)
        action_frame.pack(fill="x", padx=12, pady=(0, 10))

        tk.Button(
            action_frame,
            text="Delete Selected",
            command=self.delete_selected,
        ).pack(side="right")

    def clear_inputs(self):
        self.name_entry.delete(0, tk.END)
        self.position_entry.delete(0, tk.END)
        self.dept_entry.delete(0, tk.END)
        self.dept_entry.insert(0, "General")

    def validate_fields(self, name: str, position: str, dept: str) -> str | None:
        if not name:
            return "Employee name cannot be blank."
        elif not position:
            return "Position cannot be blank."
        elif len(name) < 2:
            return "Employee name must be at least 2 characters."
        else:
            if not dept:
                return "Department cannot be blank."
            return None

    def add_employee(self):
        name = self.name_entry.get().strip()
        position = self.position_entry.get().strip()
        dept = self.dept_entry.get().strip()

        error = self.validate_fields(name, position, dept)
        if error:
            messagebox.showwarning("Validation Error", error)
            return

        Employee.objects.create(name=name, position=position, department=dept)
        self.clear_inputs()
        self.refresh_employees()
        messagebox.showinfo("Saved", f"Added {name} to the database.")

    def open_add_modal(self):
        top = tk.Toplevel(self.root)
        top.title("Quick Add Employee")
        top.geometry("320x180")
        top.transient(self.root)
        top.grab_set()

        tk.Label(top, text="Name:").pack(pady=(12, 2))
        m_name = tk.Entry(top, width=30)
        m_name.pack()

        tk.Label(top, text="Position:").pack(pady=(8, 2))
        m_pos = tk.Entry(top, width=30)
        m_pos.pack()

        def save_from_modal():
            n = m_name.get().strip()
            p = m_pos.get().strip()
            err = self.validate_fields(n, p, "General")
            if err:
                messagebox.showwarning("Validation Error", err, parent=top)
                return
            Employee.objects.create(name=n, position=p, department="General")
            self.refresh_employees()
            top.destroy()

        tk.Button(top, text="Save", command=save_from_modal).pack(pady=14)

    def set_department_filter(self, dept: str):
        self.selected_dept = dept
        self.refresh_employees()

    def refresh_employees(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        if self.selected_dept == "All":
            queryset = Employee.objects.order_by("-id")
        else:
            queryset = Employee.objects.filter(department__iexact=self.selected_dept).order_by("-id")

        for emp in queryset:
            formatted_date = emp.date_hired.strftime("%Y-%m-%d %H:%M")
            self.tree.insert(
                "",
                tk.END,
                values=(emp.id, emp.name, emp.position, emp.department, formatted_date),
            )

        self.status_label.config(text=f"Filter: {self.selected_dept} | Total shown: {queryset.count()}")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Row", "Please select an employee row first.")
            return

        values = self.tree.item(selected[0], "values")
        emp_id = values[0]
        emp_name = values[1]

        confirm = messagebox.askyesno("Confirm Delete", f"Delete {emp_name} (ID {emp_id})?")
        if confirm:
            Employee.objects.filter(pk=emp_id).delete()
            self.refresh_employees()


if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeApp(root)
    root.mainloop()