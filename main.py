# main.py
import tkinter as tk
from datetime import datetime
import json, os, sys, uuid

# ---------- PATH ----------
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FILE = os.path.join(BASE_DIR, "tasks.json")

# ---------- COLORS ----------
BG = "#1e1e1e"
CARD = "#2d2d2d"
TEXT = "#ffffff"
DONE = "#4CAF50"
ACCENT = "#4cc9f0"

# ---------- DATABASE ----------
def load_tasks():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        tasks = json.load(f)

    for t in tasks:
        if "id" not in t:
            t["id"] = str(uuid.uuid4())

    save_tasks(tasks)
    return tasks

def save_tasks(tasks):
    with open(DB_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# ---------- TASK ----------
def add_task(name, desc, priority, due):
    tasks = load_tasks()

    try:
        dt = datetime.strptime(due, "%d-%m-%Y")
        due = dt.strftime("%d-%B-%Y")
    except:
        pass

    tasks.append({
        "id": str(uuid.uuid4()),
        "name": name,
        "description": desc,
        "priority": priority,
        "status": "Pending",
        "date_added": datetime.now().strftime("%d-%B-%Y"),
        "due_date": due
    })

    save_tasks(tasks)

def update_task(task_id, name, desc, priority, status, due):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t.update({
                "name": name,
                "description": desc,
                "priority": priority,
                "status": status,
                "due_date": due
            })
            break
    save_tasks(tasks)

def delete_task(task_id):
    tasks = load_tasks()
    tasks = [t for t in tasks if t["id"] != task_id]
    save_tasks(tasks)

# ---------- APP ----------
root = tk.Tk()

# 🔥 ADD ICON HERE
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

try:
    root.iconbitmap(resource_path("icon.ico"))
except:
    pass  # prevents crash if icon fails
root.title("To-Do-Tasks App")
root.geometry("900x700")
root.configure(bg=BG)

tk.Label(root, text="📝 To-Do-Tasks Lists", fg=ACCENT, bg=BG,
         font=("Arial", 18, "bold")).pack(pady=10)

# ---------- FILTER UI ----------
filter_frame = tk.Frame(root, bg=BG)
filter_frame.pack()

search_var = tk.StringVar()
search_entry = tk.Entry(filter_frame, textvariable=search_var,
                        bg=CARD, fg=TEXT)
search_entry.pack(side="left", padx=5)
search_entry.bind("<KeyRelease>", lambda e: refresh_tasks())

status_var = tk.StringVar(value="All")
tk.OptionMenu(filter_frame, status_var,
              "All", "Pending", "Done",
              command=lambda _: refresh_tasks()).pack(side="left")

priority_var = tk.StringVar(value="All")
tk.OptionMenu(filter_frame, priority_var,
              "All", "High", "Medium", "Low",
              command=lambda _: refresh_tasks()).pack(side="left")

due_filter = tk.StringVar(value="All")
tk.OptionMenu(filter_frame, due_filter,
              "All", "Today", "Next 3 Days", "Overdue",
              command=lambda _: refresh_tasks()).pack(side="left")

# ---------- SORTING ----------
sort_var = tk.StringVar(value="Default")
tk.OptionMenu(filter_frame, sort_var,
              "Default",
              "Name A-Z",
              "Name Z-A",
              "Newest",
              "Oldest",
              "Due Earliest",
              "Due Latest",
              command=lambda _: refresh_tasks()).pack(side="left")

# ---------- TASK FRAME ----------
task_frame = tk.Frame(root, bg=BG)
task_frame.pack(fill="both", expand=True)

# ---------- ADD ----------
def add_window():
    win = tk.Toplevel(root)

    name = tk.StringVar()
    tk.Entry(win, textvariable=name).pack()

    desc = tk.Text(win, height=4)
    desc.pack()

    priority = tk.StringVar(value="Medium")
    tk.OptionMenu(win, priority, "High", "Medium", "Low").pack()

    due = tk.StringVar()
    tk.Entry(win, textvariable=due).pack()

    def save():
        add_task(name.get(), desc.get("1.0","end-1c"), priority.get(), due.get())
        win.destroy()
        refresh_tasks()

    tk.Button(win, text="Save", command=save).pack()

# ---------- DETAIL ----------
def open_detail(task):
    win = tk.Toplevel(root)

    name = tk.StringVar(value=task["name"])
    tk.Entry(win, textvariable=name).pack()

    desc = tk.Text(win, height=4)
    desc.pack()
    desc.insert("1.0", task["description"])

    priority = tk.StringVar(value=task["priority"])
    tk.OptionMenu(win, priority, "High","Medium","Low").pack()

    status = tk.StringVar(value=task["status"])
    tk.OptionMenu(win, status, "Pending","Done").pack()

    due = tk.StringVar(value=task["due_date"])
    tk.Entry(win, textvariable=due).pack()

    def save():
        update_task(task["id"], name.get(),
                    desc.get("1.0","end-1c"),
                    priority.get(),
                    status.get(),
                    due.get())
        win.destroy()
        refresh_tasks()

    tk.Button(win, text="Save", command=save).pack()

# ---------- FILTER ----------
def apply_filters(tasks):
    query = search_var.get().lower()
    today = datetime.now()

    result = []
    for t in tasks:
        if query and query not in (t["name"] + t["description"]).lower():
            continue

        if status_var.get() != "All" and t["status"] != status_var.get():
            continue

        if priority_var.get() != "All" and t["priority"] != priority_var.get():
            continue

        if due_filter.get() != "All":
            try:
                due_dt = datetime.strptime(t["due_date"], "%d-%B-%Y")
                delta = (due_dt - today).days

                if due_filter.get() == "Today" and delta != 0:
                    continue
                if due_filter.get() == "Next 3 Days" and not (0 <= delta <= 3):
                    continue
                if due_filter.get() == "Overdue" and delta >= 0:
                    continue
            except:
                continue

        result.append(t)

    return result

# ---------- SORT ----------
def apply_sorting(tasks):
    try:
        if sort_var.get() == "Name A-Z":
            return sorted(tasks, key=lambda x: x["name"].lower())

        if sort_var.get() == "Name Z-A":
            return sorted(tasks, key=lambda x: x["name"].lower(), reverse=True)

        if sort_var.get() == "Newest":
            return sorted(tasks, key=lambda x: datetime.strptime(x["date_added"], "%d-%B-%Y"), reverse=True)

        if sort_var.get() == "Oldest":
            return sorted(tasks, key=lambda x: datetime.strptime(x["date_added"], "%d-%B-%Y"))

        if sort_var.get() == "Due Earliest":
            return sorted(tasks, key=lambda x: datetime.strptime(x["due_date"], "%d-%B-%Y"))

        if sort_var.get() == "Due Latest":
            return sorted(tasks, key=lambda x: datetime.strptime(x["due_date"], "%d-%B-%Y"), reverse=True)

    except:
        return tasks

    return tasks

# ---------- REFRESH ----------
def refresh_tasks():
    for w in task_frame.winfo_children():
        w.destroy()

    tasks = load_tasks()
    tasks = apply_filters(tasks)
    tasks = apply_sorting(tasks)

    for t in tasks:
        frame = tk.Frame(task_frame, bg=CARD)
        frame.pack(fill="x", pady=3)

        var = tk.BooleanVar(value=(t["status"]=="Done"))

        def toggle(task=t, v=var):
            update_task(task["id"], task["name"], task["description"],
                        task["priority"],
                        "Done" if v.get() else "Pending",
                        task["due_date"])
            refresh_tasks()

        tk.Checkbutton(frame, variable=var,
                       command=toggle, bg=CARD).pack(side="left")

        color = DONE if t["status"]=="Done" else TEXT

        tk.Label(frame, text=t["name"],
                 fg=color, bg=CARD,
                 font=("Arial", 12, "bold")).pack(side="left", padx=10)

        tk.Label(frame, text=t["due_date"],
                 fg="#bbb", bg=CARD).pack(side="right")

        tk.Button(frame, text="Delete",
                  command=lambda task=t: [delete_task(task["id"]), refresh_tasks()],
                  bg="#ff5555").pack(side="right")

        frame.bind("<Double-Button-1>", lambda e, task=t: open_detail(task))

# ---------- BUTTON ----------
tk.Button(root, text="+ Add Task",
          bg=ACCENT, command=add_window).pack(pady=10)

refresh_tasks()
root.mainloop()