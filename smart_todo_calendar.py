# smart_todo_calendar.py

import tkinter as tk
from tkinter import messagebox, simpledialog
from tkcalendar import Calendar
from datetime import datetime
import json, os
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

DATA_FILE = "tasks.json"

# ---------------- Task 클래스 ----------------
class Task:
    def __init__(self, date, title, description="", priority="Medium", completed=False, repeat=None, types=None):
        self.date = self.format_date(date)
        self.title = title
        self.description = description
        self.priority = priority
        self.completed = completed
        self.repeat = repeat
        self.types = types if types else []

    def format_date(self, date_str):
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            dt = datetime.strptime(date_str, "%m/%d/%y")
        return dt.strftime("%Y-%m-%d")

    def to_dict(self):
        return {
            "date": self.date,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "completed": self.completed,
            "repeat": self.repeat,
            "types": self.types
        }

# ---------------- Task Manager ----------------
class TaskManager:
    def __init__(self):
        self.tasks = []
        self.load_tasks()

    def add_task(self, task):
        self.tasks.append(task)
        self.save_tasks()

    def remove_task(self, task):
        if task in self.tasks:
            self.tasks.remove(task)
            self.save_tasks()

    def save_tasks(self):
        with open(DATA_FILE, "w") as f:
            json.dump([task.to_dict() for task in self.tasks], f, indent=2)

    def load_tasks(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.tasks = [Task(**item) for item in data]

    def get_tasks_by_date(self, date):
        result = []
        for task in self.tasks:
            if task.date == date:
                result.append(task)
            if task.repeat == "Weekly":
                d_task = datetime.strptime(task.date, "%Y-%m-%d")
                d_sel = datetime.strptime(date, "%Y-%m-%d")
                if d_task.weekday() == d_sel.weekday() and d_task < d_sel:
                    result.append(task)
            if task.repeat == "Monthly":
                d_task = datetime.strptime(task.date, "%Y-%m-%d")
                d_sel = datetime.strptime(date, "%Y-%m-%d")
                if d_task.day == d_sel.day and d_task < d_sel:
                    result.append(task)
        return result

    def get_statistics(self):
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t.completed])
        return total, completed

    def search_tasks(self, keyword):
        return [t for t in self.tasks if keyword.lower() in t.title.lower()]

# ---------------- GUI ----------------
class TodoApp:
    PRIORITY_COLORS = {"High": "#e74c3c", "Medium": "#f39c12", "Low": "#27ae60"}

    def __init__(self, root):
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")
        self.root = root
        self.root.title("Smart TO DO Calendar")
        self.manager = TaskManager()
        self.selected_date = datetime.today().strftime("%Y-%m-%d")

        # ---------------- 전체 레이아웃 ----------------
        self.left_frame = tk.Frame(root, bg="#f0f0f0")
        self.left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ns")
        self.middle_frame = tk.Frame(root, bg="#ffffff")
        self.middle_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.right_frame = tk.Frame(root, bg="#f7f7f7")
        self.right_frame.grid(row=0, column=2, padx=10, pady=10, sticky="ns")
        root.grid_columnconfigure(1, weight=1)
        root.grid_rowconfigure(0, weight=1)

        # ---------- 좌측: 오늘 날짜 라벨 ----------
        self.today_label = tk.Label(self.left_frame, text=f"오늘: {datetime.today().strftime('%Y-%m-%d')}",
                                    font=("Arial", 14, "bold"), bg="#f0f0f0")
        self.today_label.pack(pady=(0,5))

        # ---------- 좌측: 달력 ----------
        self.cal = Calendar(self.left_frame, selectmode="day", font=("Arial",12),
                            borderwidth=0, relief="flat", background="#ffffff",
                            foreground="#000000", headersbackground="#dfe6e9",
                            headersforeground="#2d3436", selectbackground="#ffeaa7",
                            selectforeground="#2d3436")
        self.cal.pack(ipadx=80, ipady=60, pady=5)
        self.cal.bind("<<CalendarSelected>>", self.date_selected)
        ctk.CTkButton(self.left_frame, text="Today", command=self.go_today, corner_radius=15).pack(pady=5)

        # ---------- 좌측: 오늘 할 일 박스 ----------
        self.today_tasks_frame = tk.LabelFrame(self.left_frame, text="오늘의 할 일", font=("Arial",11), bd=2, relief="groove")
        self.today_tasks_frame.pack(fill="both", expand=True, pady=5, padx=5)
        self.today_tasks_listbox = tk.Listbox(self.today_tasks_frame, width=30, height=8, font=("Arial",12))
        self.today_tasks_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        # ---------- 중간: Task 리스트 ----------
        self.list_frame = tk.Frame(self.middle_frame, width=400, height=300, bd=2, relief="groove")
        self.list_frame.pack_propagate(False)
        self.list_frame.pack(fill="both", expand=False)
        self.task_listbox = tk.Listbox(self.list_frame, width=50, height=20, font=("Arial", 12))
        self.task_listbox.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar = tk.Scrollbar(self.list_frame, orient="vertical", command=self.task_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.task_listbox.config(yscrollcommand=scrollbar.set)
        self.task_listbox.bind("<Double-Button-1>", self.toggle_complete_doubleclick)

        # ---------- 중간 하단: Statistics ----------
        self.stats_frame = tk.Frame(self.middle_frame, bg="#e0e0e0", bd=2, relief="groove")
        self.stats_frame.pack(fill="both", expand=True, pady=5, padx=5)
        self.stats_label = tk.Label(self.stats_frame, text="", font=("Arial",12), bg="#e0e0e0")
        self.stats_label.pack(padx=5, pady=5)

        self.fig = Figure(figsize=(3,3), dpi=80)
        self.ax = self.fig.add_subplot(111)
        self.ax.axis('equal')
        self.ax.set_frame_on(False)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.stats_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # ---------- 우측: 버튼 + 검색 ----------
        tk.Label(self.right_frame, text="Search / Filter", font=("Arial",11), bg="#f7f7f7").pack(pady=5)
        self.search_var = tk.StringVar()
        tk.Entry(self.right_frame, textvariable=self.search_var, font=("Arial",11)).pack(pady=(0,5))
        ctk.CTkButton(self.right_frame, text="Search", command=self.search_tasks, corner_radius=15).pack(pady=(0,8))
        ctk.CTkButton(self.right_frame, text="Show All", command=self.show_all_tasks, corner_radius=15).pack(pady=(0,12))

        tk.Label(self.right_frame, text="Actions", font=("Arial",11), bg="#f7f7f7").pack(pady=10)
        action_buttons = [("Add Task", self.add_task_modal, "#e67e22"),
                          ("Delete Task", self.delete_task, "#c0392b"),
                          ("Toggle Complete", self.toggle_complete, "#8e44ad"),
                          ("Move Task", self.move_task, "#16a085")]
        for text, cmd, color in action_buttons:
            b = ctk.CTkButton(self.right_frame, text=text, command=cmd, corner_radius=15, height=40)
            b.pack(pady=8, fill="x")

        self.refresh_task_list()

    # ---------------- 이벤트 ----------------
    def date_selected(self, event):
        sel = self.cal.get_date()
        self.selected_date = datetime.strptime(sel, "%m/%d/%y").strftime("%Y-%m-%d")
        self.refresh_task_list()

    def go_today(self):
        today = datetime.today()
        self.selected_date = today.strftime("%Y-%m-%d")
        self.cal.selection_set(today)
        self.refresh_task_list()

    def refresh_task_list(self, tasks=None):
        self.task_listbox.delete(0, tk.END)
        self.today_tasks_listbox.delete(0, tk.END)

        if tasks is None:
            tasks = self.manager.get_tasks_by_date(self.selected_date)

        # Task 리스트 표시
        for task in tasks:
            display_text = f"[✓] {task.title} ({task.priority})" if task.completed else f"[ ] {task.title} ({task.priority})"
            color = "light gray" if task.completed else self.PRIORITY_COLORS.get(task.priority, "black")
            self.task_listbox.insert(tk.END, display_text)
            self.task_listbox.itemconfig(tk.END, fg=color)

        today_tasks = self.manager.get_tasks_by_date(datetime.today().strftime("%Y-%m-%d"))
        for t in today_tasks:
            self.today_tasks_listbox.insert(tk.END, f"{'[✓]' if t.completed else '[ ]'} {t.title} ({t.priority})")

        self.refresh_statistics()

    # ---------------- Task 조작 ----------------
    def toggle_complete_doubleclick(self, event):
        index = self.task_listbox.curselection()
        if not index: return
        tasks = self.manager.get_tasks_by_date(self.selected_date)
        task = tasks[index[0]]
        task.completed = not task.completed
        self.manager.save_tasks()
        self.refresh_task_list()

    def add_task_modal(self):
        modal = tk.Toplevel(self.root)
        modal.title("Add Task")
        modal.geometry("450x300")
        modal.grab_set()
        modal.update_idletasks()
        x = (modal.winfo_screenwidth() - 550) // 2
        y = (modal.winfo_screenheight() - 400) // 2
        modal.geometry(f"+{x}+{y}")

        # Title
        tk.Label(modal, text="Title:").grid(row=0,column=0,padx=5,pady=5,sticky="e")
        title_var = tk.StringVar()
        entry_title = tk.Entry(modal, textvariable=title_var, width=40)
        entry_title.grid(row=0,column=1,padx=5,pady=5)
        entry_title.focus()

        # Description
        tk.Label(modal, text="Description:").grid(row=1,column=0,padx=5,pady=5,sticky="e")
        desc_var = tk.StringVar()
        tk.Entry(modal, textvariable=desc_var, width=40).grid(row=1,column=1,padx=5,pady=5)

        # Priority & Repeat
        pr_frame = tk.Frame(modal)
        pr_frame.grid(row=2,column=0,columnspan=2,pady=10, padx=10, sticky="w")

        # Priority
        priority_var = tk.StringVar(value="Medium")
        pf = tk.Frame(pr_frame)
        pf.pack(side="left", padx=(90,50))
        tk.Label(pf, text="Priority:").pack(anchor="w")
        for p in ["High","Medium","Low"]:
            tk.Radiobutton(pf, text=p, variable=priority_var, value=p).pack(anchor="w")

        # Repeat
        repeat_var = tk.StringVar(value="None")
        rf = tk.Frame(pr_frame)
        rf.pack(side="left")
        tk.Label(rf, text="Repeat:").pack(anchor="w")
        for r in ["None","Weekly","Monthly"]:
            tk.Radiobutton(rf, text=r, variable=repeat_var, value=r).pack(anchor="w")

        # Types
        tk.Label(modal,text="Types:").grid(row=3,column=0,padx=5,pady=5,sticky="ne")
        types_vars = {}
        tf = tk.Frame(modal)
        tf.grid(row=3,column=1, columnspan=2, sticky="w")
        types_list = ["Work", "School", "Study", "Personal", "Hobby", "Japanese", "Dev", "Others"]
        for i, t in enumerate(types_list):
            var = tk.IntVar()
            tk.Checkbutton(tf, text=t, variable=var).grid(row=i//4, column=i%4, sticky="w", padx=5, pady=2)
            types_vars[t] = var

        # Save Button
        def save_task():
            title = title_var.get()
            desc = desc_var.get()
            priority = priority_var.get()
            repeat = repeat_var.get() if repeat_var.get() != "None" else None
            types_selected = [t for t,v in types_vars.items() if v.get()==1]
            if not title:
                messagebox.showwarning("Error","Title cannot be empty.")
                return
            task = Task(date=self.selected_date, title=title, description=desc, priority=priority, repeat=repeat, types=types_selected)
            self.manager.add_task(task)
            self.refresh_task_list()
            modal.destroy()

        ctk.CTkButton(modal,text="Save",command=save_task, corner_radius=15).grid(row=4,column=0,columnspan=2,pady=15)

    def show_all_tasks(self):
        self.refresh_task_list(tasks=self.manager.tasks)

    def delete_task(self):
        index = self.task_listbox.curselection()
        if not index: messagebox.showwarning("Select Task","Select a task."); return
        tasks = self.manager.get_tasks_by_date(self.selected_date)
        task = tasks[index[0]]
        self.manager.remove_task(task)
        self.refresh_task_list()

    def toggle_complete(self):
        index = self.task_listbox.curselection()
        if not index: messagebox.showwarning("Select Task","Select a task."); return
        tasks = self.manager.get_tasks_by_date(self.selected_date)
        task = tasks[index[0]]
        task.completed = not task.completed
        self.manager.save_tasks()
        self.refresh_task_list()

    def move_task(self):
        index = self.task_listbox.curselection()
        if not index: messagebox.showwarning("Select Task","Select a task."); return
        new_date = simpledialog.askstring("Move Task","Enter new date (YYYY-MM-DD):")
        try:
            datetime.strptime(new_date,"%Y-%m-%d")
        except:
            messagebox.showerror("Error","Invalid date format.")
            return
        tasks = self.manager.get_tasks_by_date(self.selected_date)
        task = tasks[index[0]]
        task.date = new_date
        self.manager.save_tasks()
        self.refresh_task_list()

    def refresh_statistics(self):
        total, completed = self.manager.get_statistics()
        pending = total - completed
        self.stats_label.config(text=f"Total: {total} | Completed: {completed} | Pending: {pending}")

        # 원형 그래프
        self.ax.clear()
        self.ax.pie([completed,pending], labels=[f"Completed ({completed})",f"Pending ({pending})"],
                    autopct="%1.1f%%", colors=["#27ae60","#e74c3c"])
        self.ax.set_frame_on(False)
        self.canvas.draw()

    def search_tasks(self):
        keyword = self.search_var.get()
        if not keyword: return
        tasks = self.manager.search_tasks(keyword)
        self.refresh_task_list(tasks)

# ---------------- 실행 ----------------
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1200x700")
    root.configure(bg="#ffffff")
    app = TodoApp(root)
    root.mainloop()
