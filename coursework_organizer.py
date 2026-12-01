# Coursework Organizer
# Keeps track of homework and assignments and saves them to a file.

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coursework.json")

PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Not Started", "In Progress", "Done"]


def load_work(filename):
    if not os.path.exists(filename):
        return []
    try:
        with open(filename) as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def save_work(filename, work):
    with open(filename, "w") as f:
        json.dump(work, f, indent=2)


def check_date(text):
    # due date has to be YYYY-MM-DD or empty
    if text == "":
        return True
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def days_left(item, today=None):
    if item["due"] == "":
        return None
    if today is None:
        today = date.today()
    due = datetime.strptime(item["due"], "%Y-%m-%d").date()
    return (due - today).days


def get_color(item, today=None):
    if item["status"] == "Done":
        return "done"
    left = days_left(item, today)
    if left is None:
        return ""
    if left < 0:
        return "overdue"
    if left <= 3:
        return "soon"
    return ""


def sort_work(work, sort_by):
    if sort_by == "Due Date":
        # items without a due date go at the end
        return sorted(work, key=lambda w: w["due"] or "9999-99-99")
    if sort_by == "Priority":
        return sorted(work, key=lambda w: PRIORITIES.index(w["priority"]))
    if sort_by == "Course":
        return sorted(work, key=lambda w: w["course"].lower())
    if sort_by == "Status":
        return sorted(work, key=lambda w: STATUSES.index(w["status"]))
    return work


def filter_work(work, show, search, today=None):
    result = []
    for item in work:
        if search.lower() not in (item["title"] + " " + item["course"]).lower():
            continue
        if show == "Not Done" and item["status"] == "Done":
            continue
        if show == "Done" and item["status"] != "Done":
            continue
        if show == "Overdue" and get_color(item, today) != "overdue":
            continue
        result.append(item)
    return result


class App:
    def __init__(self, root, filename=DATA_FILE):
        self.root = root
        self.filename = filename
        self.work = load_work(filename)
        self.selected = None

        root.title("Coursework Organizer")
        root.geometry("1000x550")

        self.make_form()
        self.make_list()
        self.show_list()

    def make_form(self):
        form = tk.LabelFrame(self.root, text="Coursework", padx=10, pady=10)
        form.pack(side="left", fill="y", padx=10, pady=10)

        tk.Label(form, text="Title").grid(row=0, column=0, sticky="w")
        self.title_box = tk.Entry(form, width=25)
        self.title_box.grid(row=0, column=1, pady=3)

        tk.Label(form, text="Course").grid(row=1, column=0, sticky="w")
        self.course_box = tk.Entry(form, width=25)
        self.course_box.grid(row=1, column=1, pady=3)

        tk.Label(form, text="Due (YYYY-MM-DD)").grid(row=2, column=0, sticky="w")
        self.due_box = tk.Entry(form, width=25)
        self.due_box.grid(row=2, column=1, pady=3)

        tk.Label(form, text="Priority").grid(row=3, column=0, sticky="w")
        self.priority_box = ttk.Combobox(form, values=PRIORITIES, state="readonly", width=22)
        self.priority_box.grid(row=3, column=1, pady=3)

        tk.Label(form, text="Status").grid(row=4, column=0, sticky="w")
        self.status_box = ttk.Combobox(form, values=STATUSES, state="readonly", width=22)
        self.status_box.grid(row=4, column=1, pady=3)

        tk.Label(form, text="Notes").grid(row=5, column=0, sticky="nw")
        self.notes_box = tk.Text(form, width=25, height=6)
        self.notes_box.grid(row=5, column=1, pady=3)

        tk.Button(form, text="Add", bg="#4CAF50", fg="white", width=20,
                  command=self.add).grid(row=6, column=0, columnspan=2, pady=(10, 3))
        tk.Button(form, text="Save Changes", width=20,
                  command=self.update).grid(row=7, column=0, columnspan=2, pady=3)
        tk.Button(form, text="Clear Form", width=20,
                  command=self.clear_form).grid(row=8, column=0, columnspan=2, pady=3)

        self.clear_form()

    def make_list(self):
        right = tk.Frame(self.root)
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        top = tk.Frame(right)
        top.pack(fill="x")
        tk.Label(top, text="Search:").pack(side="left")
        self.search_box = tk.Entry(top, width=20)
        self.search_box.pack(side="left", padx=5)
        self.search_box.bind("<KeyRelease>", lambda e: self.show_list())

        tk.Label(top, text="Show:").pack(side="left", padx=(10, 0))
        self.show_box = ttk.Combobox(top, values=["All", "Not Done", "Done", "Overdue"],
                                     state="readonly", width=10)
        self.show_box.set("All")
        self.show_box.pack(side="left", padx=5)
        self.show_box.bind("<<ComboboxSelected>>", lambda e: self.show_list())

        tk.Label(top, text="Sort by:").pack(side="left", padx=(10, 0))
        self.sort_box = ttk.Combobox(top, values=["Due Date", "Priority", "Course", "Status"],
                                     state="readonly", width=10)
        self.sort_box.set("Due Date")
        self.sort_box.pack(side="left", padx=5)
        self.sort_box.bind("<<ComboboxSelected>>", lambda e: self.show_list())

        columns = ("title", "course", "due", "priority", "status")
        self.table = ttk.Treeview(right, columns=columns, show="headings")
        for col in columns:
            self.table.heading(col, text=col.capitalize())
            self.table.column(col, width=90)
        self.table.column("title", width=180)
        self.table.pack(fill="both", expand=True, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.pick_item)

        self.table.tag_configure("overdue", background="#ffcccc")
        self.table.tag_configure("soon", background="#fff3b0")
        self.table.tag_configure("done", background="#d4f4d4")

        buttons = tk.Frame(right)
        buttons.pack(fill="x")
        tk.Button(buttons, text="Mark Done", command=self.mark_done).pack(side="left")
        tk.Button(buttons, text="Delete", command=self.delete).pack(side="left", padx=5)
        tk.Button(buttons, text="Clear Completed", command=self.clear_completed).pack(side="left")
        self.count_label = tk.Label(buttons, text="")
        self.count_label.pack(side="right")

    def show_list(self):
        self.table.delete(*self.table.get_children())
        items = filter_work(self.work, self.show_box.get(), self.search_box.get())
        items = sort_work(items, self.sort_box.get())
        for item in items:
            # find where this item is in self.work so we know which one to edit
            index = [i for i, w in enumerate(self.work) if w is item][0]
            self.table.insert("", "end", iid=str(index), tags=(get_color(item),),
                              values=(item["title"], item["course"], item["due"],
                                      item["priority"], item["status"]))
        done = len([w for w in self.work if w["status"] == "Done"])
        self.count_label.config(text=f"{done} of {len(self.work)} done")

    def read_form(self):
        item = {
            "title": self.title_box.get().strip(),
            "course": self.course_box.get().strip(),
            "due": self.due_box.get().strip(),
            "priority": self.priority_box.get(),
            "status": self.status_box.get(),
            "notes": self.notes_box.get("1.0", "end").strip(),
        }
        if item["title"] == "":
            messagebox.showwarning("Oops", "Please enter a title.")
            return None
        if not check_date(item["due"]):
            messagebox.showwarning("Oops", "Due date should look like 2026-12-25.")
            return None
        return item

    def clear_form(self):
        self.selected = None
        self.title_box.delete(0, "end")
        self.course_box.delete(0, "end")
        self.due_box.delete(0, "end")
        self.priority_box.set("Medium")
        self.status_box.set("Not Started")
        self.notes_box.delete("1.0", "end")

    def pick_item(self, event):
        chosen = self.table.selection()
        if not chosen:
            return
        self.clear_form()
        self.selected = int(chosen[0])
        item = self.work[self.selected]
        self.title_box.insert(0, item["title"])
        self.course_box.insert(0, item["course"])
        self.due_box.insert(0, item["due"])
        self.priority_box.set(item["priority"])
        self.status_box.set(item["status"])
        self.notes_box.insert("1.0", item["notes"])

    def add(self):
        item = self.read_form()
        if item:
            self.work.append(item)
            self.save()
            self.clear_form()

    def update(self):
        if self.selected is None:
            messagebox.showinfo("Oops", "Pick something from the list first.")
            return
        item = self.read_form()
        if item:
            self.work[self.selected] = item
            self.save()

    def mark_done(self):
        for i in self.table.selection():
            self.work[int(i)]["status"] = "Done"
        self.save()

    def delete(self):
        chosen = self.table.selection()
        if not chosen:
            return
        if messagebox.askyesno("Delete", "Delete the selected coursework?"):
            for i in sorted([int(i) for i in chosen], reverse=True):
                self.work.pop(i)
            self.clear_form()
            self.save()

    def clear_completed(self):
        self.work = [w for w in self.work if w["status"] != "Done"]
        self.clear_form()
        self.save()

    def save(self):
        save_work(self.filename, self.work)
        self.show_list()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
