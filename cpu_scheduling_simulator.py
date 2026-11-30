
from collections import deque
import tkinter as tk
from tkinter import ttk, messagebox


# =====================================================
# CPU SCHEDULING ALGORITHMS
# =====================================================

def add_segment(gantt, pid, start, end, merge=True):
    if merge and gantt and gantt[-1][0] == pid and gantt[-1][2] == start:
        gantt[-1] = (pid, gantt[-1][1], end)
    else:
        gantt.append((pid, start, end))


def calculate_metrics(processes, completion, first_start):
    results = []

    for p in processes:
        pid = p["pid"]
        at = p["at"]
        bt = p["bt"]

        ct = completion[pid]
        tat = ct - at
        wt = tat - bt
        rt = first_start[pid] - at

        results.append({
            "pid": pid,
            "at": at,
            "bt": bt,
            "ct": ct,
            "tat": tat,
            "wt": wt,
            "rt": rt
        })

    return results


# =====================================================
# 1. FCFS
# =====================================================

def fcfs(processes):
    gantt = []
    completion = {}
    first_start = {}
    time = 0

    ordered = sorted(processes, key=lambda p: (p["at"], p["order"]))

    for p in ordered:
        if time < p["at"]:
            add_segment(gantt, "IDLE", time, p["at"])
            time = p["at"]

        pid = p["pid"]
        first_start[pid] = time

        start = time
        time += p["bt"]

        add_segment(gantt, pid, start, time)
        completion[pid] = time

    return calculate_metrics(processes, completion, first_start), gantt


# =====================================================
# 2. SJF - NON PREEMPTIVE
# =====================================================

def sjf(processes):
    gantt = []
    completion = {}
    first_start = {}

    remaining = processes.copy()
    time = 0

    while remaining:
        available = [
            p for p in remaining if p["at"] <= time
        ]

        if not available:
            next_time = min(p["at"] for p in remaining)
            add_segment(gantt, "IDLE", time, next_time)
            time = next_time
            continue

        current = min(
            available,
            key=lambda p: (p["bt"], p["at"], p["order"])
        )

        pid = current["pid"]
        first_start[pid] = time

        start = time
        time += current["bt"]

        add_segment(gantt, pid, start, time)
        completion[pid] = time

        remaining.remove(current)

    return calculate_metrics(processes, completion, first_start), gantt


# =====================================================
# 3. SRTF - PREEMPTIVE
# =====================================================

def srtf(processes):
    gantt = []
    completion = {}
    first_start = {}

    remaining = {
        p["pid"]: p["bt"] for p in processes
    }

    time = 0
    finished = 0
    n = len(processes)

    while finished < n:

        available = [
            p for p in processes
            if p["at"] <= time and remaining[p["pid"]] > 0
        ]

        if not available:
            next_time = min(
                p["at"] for p in processes
                if remaining[p["pid"]] > 0
            )
            add_segment(gantt, "IDLE", time, next_time)
            time = next_time
            continue

        current = min(
            available,
            key=lambda p: (
                remaining[p["pid"]],
                p["at"],
                p["order"]
            )
        )

        pid = current["pid"]

        if pid not in first_start:
            first_start[pid] = time

        add_segment(gantt, pid, time, time + 1)

        remaining[pid] -= 1
        time += 1

        if remaining[pid] == 0:
            completion[pid] = time
            finished += 1

    return calculate_metrics(processes, completion, first_start), gantt


# =====================================================
# 4. ROUND ROBIN
# =====================================================

def round_robin(processes, quantum):
    gantt = []
    completion = {}
    first_start = {}

    remaining = {
        p["pid"]: p["bt"] for p in processes
    }

    ordered = sorted(processes, key=lambda p: (p["at"], p["order"]))

    ready_queue = deque()
    time = 0
    index = 0

    while index < len(ordered) or ready_queue:

        while index < len(ordered) and ordered[index]["at"] <= time:
            ready_queue.append(ordered[index])
            index += 1

        if not ready_queue:
            next_time = ordered[index]["at"]
            add_segment(gantt, "IDLE", time, next_time)
            time = next_time
            continue

        current = ready_queue.popleft()
        pid = current["pid"]

        if pid not in first_start:
            first_start[pid] = time

        start = time
        execution = min(quantum, remaining[pid])

        time += execution
        remaining[pid] -= execution

        add_segment(gantt, pid, start, time, merge=False)

        while index < len(ordered) and ordered[index]["at"] <= time:
            ready_queue.append(ordered[index])
            index += 1

        if remaining[pid] > 0:
            ready_queue.append(current)
        else:
            completion[pid] = time

    return calculate_metrics(processes, completion, first_start), gantt


# =====================================================
# GUI APPLICATION
# =====================================================

class CPUScheduler:

    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduling Algorithm Simulator")
        self.root.geometry("1150x780")
        self.root.minsize(900, 650)
        self.root.configure(bg="#F3F4F8")

        self.processes = []
        self.order = 0

        self.colors = [
            "#6257D9", "#0E9F8A", "#E69A35",
            "#DB5791", "#3182CE", "#8B5CF6",
            "#1596B3", "#65A30D"
        ]

        self.setup_style()
        self.create_gui()

        self.load_sample()

    # -------------------------------------------------
    # STYLE
    # -------------------------------------------------

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#202638",
            rowheight=28,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E8EAF2"
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 9),
            padding=7
        )

        style.configure(
            "TNotebook.Tab",
            padding=[15, 8],
            font=("Segoe UI", 10, "bold")
        )

    # -------------------------------------------------
    # MAIN GUI
    # -------------------------------------------------

    def create_gui(self):

        main = tk.Frame(self.root, bg="#F3F4F8")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # HEADER
        header = tk.Frame(main, bg="#252B43", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="CPU SCHEDULING SIMULATOR",
            bg="#252B43",
            fg="white",
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 0))

        tk.Label(
            header,
            text="FCFS  |  SJF  |  SRTF  |  ROUND ROBIN",
            bg="#252B43",
            fg="#C8CCE0",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=21)

        # INPUT SECTION
        input_frame = tk.LabelFrame(
            main,
            text=" PROCESS INPUT ",
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10
        )
        input_frame.pack(fill="x", pady=12)

        fields = tk.Frame(input_frame, bg="white")
        fields.pack(fill="x")

        labels = [
            "Process ID",
            "Arrival Time",
            "Burst Time",
            "Time Quantum"
        ]

        self.entries = []

        for i, label in enumerate(labels):
            tk.Label(
                fields,
                text=label,
                bg="white",
                fg="#444B60",
                font=("Segoe UI", 9, "bold")
            ).grid(row=0, column=i, sticky="w", padx=5)

            entry = tk.Entry(
                fields,
                font=("Segoe UI", 11),
                relief="solid",
                bd=1
            )
            entry.grid(
                row=1,
                column=i,
                sticky="ew",
                padx=5,
                pady=5,
                ipady=5
            )

            fields.columnconfigure(i, weight=1)
            self.entries.append(entry)

        self.entries[3].insert(0, "2")

        # BUTTONS
        buttons = tk.Frame(input_frame, bg="white")
        buttons.pack(fill="x", pady=8)

        tk.Button(
            buttons,
            text="+ ADD PROCESS",
            bg="#6257D9",
            fg="white",
            relief="flat",
            padx=12,
            pady=7,
            command=self.add_process
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="DELETE SELECTED",
            bg="#E5E7EB",
            fg="#252B43",
            relief="flat",
            padx=12,
            pady=7,
            command=self.delete_process
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="CLEAR ALL",
            bg="#E5E7EB",
            fg="#252B43",
            relief="flat",
            padx=12,
            pady=7,
            command=self.clear_all
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="LOAD SAMPLE",
            bg="#E5E7EB",
            fg="#252B43",
            relief="flat",
            padx=12,
            pady=7,
            command=self.load_sample
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="RUN ALL SIMULATIONS",
            bg="#15966F",
            fg="white",
            relief="flat",
            padx=18,
            pady=9,
            font=("Segoe UI", 9, "bold"),
            command=self.run_all
        ).pack(side="right", padx=3)

        # PROCESS TABLE
        table_frame = tk.LabelFrame(
            main,
            text=" PROCESS LIST ",
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=8
        )
        table_frame.pack(fill="x", pady=(0, 12))

        self.process_table = ttk.Treeview(
            table_frame,
            columns=("pid", "at", "bt"),
            show="headings",
            height=4,
            selectmode="extended"
        )

        for col, title, width in [
            ("pid", "PROCESS ID", 180),
            ("at", "ARRIVAL TIME", 180),
            ("bt", "BURST TIME", 180)
        ]:
            self.process_table.heading(col, text=title)
            self.process_table.column(
                col, width=width, anchor="center"
            )

        self.process_table.pack(fill="x")

        # RESULTS
        result_frame = tk.LabelFrame(
            main,
            text=" SIMULATION RESULTS ",
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10
        )
        result_frame.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(result_frame)
        self.notebook.pack(fill="both", expand=True)

        self.tabs = {}

        for key, title in [
            ("FCFS", "FCFS"),
            ("SJF", "SJF"),
            ("SRTF", "SRTF"),
            ("RR", "ROUND ROBIN"),
            ("COMPARE", "COMPARISON")
        ]:
            tab = tk.Frame(self.notebook, bg="white")
            self.notebook.add(tab, text=title)
            self.tabs[key] = tab

        self.status = tk.Label(
            main,
            text="Ready. Add processes or use the sample data.",
            bg="#F3F4F8",
            fg="#667085",
            font=("Segoe UI", 9)
        )
        self.status.pack(anchor="w", pady=8)

    # -------------------------------------------------
    # PROCESS MANAGEMENT
    # -------------------------------------------------

    def add_process(self):

        pid = self.entries[0].get().strip()

        if not pid:
            messagebox.showerror("Input Error", "Enter a Process ID.")
            return

        if any(p["pid"] == pid for p in self.processes):
            messagebox.showerror("Input Error", "Process ID already exists.")
            return

        try:
            at = int(self.entries[1].get())
            bt = int(self.entries[2].get())
        except ValueError:
            messagebox.showerror(
                "Input Error",
                "Arrival Time and Burst Time must be integers."
            )
            return

        if at < 0 or bt <= 0:
            messagebox.showerror(
                "Input Error",
                "Arrival Time must be nonnegative and Burst Time must be positive."
            )
            return

        process = {
            "pid": pid,
            "at": at,
            "bt": bt,
            "order": self.order
        }

        self.order += 1
        self.processes.append(process)

        self.process_table.insert(
            "",
            "end",
            values=(pid, at, bt)
        )

        for entry in self.entries[:3]:
            entry.delete(0, "end")

        self.entries[0].focus()

        self.status.config(text=f"Process {pid} added successfully.")

    def delete_process(self):

        selected = self.process_table.selection()

        if not selected:
            messagebox.showinfo(
                "Delete Process",
                "Select a process first."
            )
            return

        selected_ids = {
            self.process_table.item(item, "values")[0]
            for item in selected
        }

        self.processes = [
            p for p in self.processes
            if p["pid"] not in selected_ids
        ]

        for item in selected:
            self.process_table.delete(item)

        self.status.config(text="Selected processes deleted.")

    def clear_all(self):

        self.processes.clear()
        self.order = 0

        for item in self.process_table.get_children():
            self.process_table.delete(item)

        for tab in self.tabs.values():
            for widget in tab.winfo_children():
                widget.destroy()

        self.status.config(text="All processes cleared.")

    def load_sample(self):

        self.clear_all()

        sample = [
            ("P1", 0, 5),
            ("P2", 1, 3),
            ("P3", 2, 8),
            ("P4", 3, 2)
        ]

        for pid, at, bt in sample:

            self.processes.append({
                "pid": pid,
                "at": at,
                "bt": bt,
                "order": self.order
            })

            self.order += 1

            self.process_table.insert(
                "",
                "end",
                values=(pid, at, bt)
            )

        self.entries[3].delete(0, "end")
        self.entries[3].insert(0, "2")

        self.status.config(text="Sample processes loaded.")

    # -------------------------------------------------
    # RUN SIMULATIONS
    # -------------------------------------------------

    def run_all(self):

        if not self.processes:
            messagebox.showerror(
                "Missing Processes",
                "Please add at least one process."
            )
            return

        try:
            quantum = int(self.entries[3].get())
        except ValueError:
            messagebox.showerror(
                "Invalid Quantum",
                "Time Quantum must be an integer."
            )
            return

        if quantum <= 0:
            messagebox.showerror(
                "Invalid Quantum",
                "Time Quantum must be greater than zero."
            )
            return

        processes = [p.copy() for p in self.processes]

        self.results = {
            "FCFS": fcfs(processes),
            "SJF": sjf(processes),
            "SRTF": srtf(processes)
        }

        rr_results, rr_gantt = round_robin(processes, quantum)
        self.results["RR"] = (rr_results, rr_gantt)

        for key, (results, gantt) in self.results.items():
            self.display_result(key, results, gantt)

        self.display_comparison(quantum)

        self.notebook.select(self.tabs["FCFS"])
        self.status.config(text="All simulations completed successfully!")

    # -------------------------------------------------
    # DISPLAY GANTT CHART AND PROCESS DETAILS
    # -------------------------------------------------

    def display_result(self, key, results, gantt):

        tab = self.tabs[key]

        for widget in tab.winfo_children():
            widget.destroy()

        title = {
            "FCFS": "FIRST COME FIRST SERVED",
            "SJF": "SHORTEST JOB FIRST",
            "SRTF": "SHORTEST REMAINING TIME FIRST",
            "RR": "ROUND ROBIN"
        }

        tk.Label(
            tab,
            text=title[key],
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", pady=8)

        # GANTT CHART
        gantt_frame = tk.LabelFrame(
            tab,
            text=" GANTT CHART ",
            bg="white",
            font=("Segoe UI", 9, "bold"),
            padx=5,
            pady=5
        )
        gantt_frame.pack(fill="x", pady=5)

        canvas_frame = tk.Frame(gantt_frame, bg="white")
        canvas_frame.pack(fill="x")

        canvas = tk.Canvas(
            canvas_frame,
            height=105,
            bg="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            canvas_frame,
            orient="horizontal",
            command=canvas.xview
        )

        canvas.configure(xscrollcommand=scrollbar.set)
        canvas.pack(fill="x")
        scrollbar.pack(fill="x")

        self.draw_gantt(canvas, gantt)

        # PROCESS DETAILS
        detail_frame = tk.LabelFrame(
            tab,
            text=" PROCESS DETAILS ",
            bg="white",
            font=("Segoe UI", 9, "bold"),
            padx=5,
            pady=5
        )
        detail_frame.pack(fill="both", expand=True, pady=5)

        columns = ("pid", "at", "bt", "ct", "tat", "wt", "rt")

        table = ttk.Treeview(
            detail_frame,
            columns=columns,
            show="headings",
            height=5
        )

        headings = {
            "pid": "PID",
            "at": "AT",
            "bt": "BT",
            "ct": "CT",
            "tat": "TAT",
            "wt": "WT",
            "rt": "RT"
        }

        for col in columns:
            table.heading(col, text=headings[col])
            table.column(col, width=80, anchor="center")

        for r in results:
            table.insert(
                "",
                "end",
                values=(
                    r["pid"],
                    r["at"],
                    r["bt"],
                    r["ct"],
                    r["tat"],
                    r["wt"],
                    r["rt"]
                )
            )

        table.pack(fill="both", expand=True)

        # AVERAGES
        n = len(results)

        avg_tat = sum(r["tat"] for r in results) / n
        avg_wt = sum(r["wt"] for r in results) / n
        avg_rt = sum(r["rt"] for r in results) / n

        average_frame = tk.Frame(tab, bg="white")
        average_frame.pack(fill="x", pady=10)

        for label, value in [
            ("Average TAT", avg_tat),
            ("Average WT", avg_wt),
            ("Average RT", avg_rt)
        ]:
            tk.Label(
                average_frame,
                text=f"{label}: {value:.2f}",
                bg="#EDEBFF",
                fg="#5145CD",
                font=("Segoe UI", 9, "bold"),
                padx=12,
                pady=8
            ).pack(side="left", padx=5)

    # -------------------------------------------------
    # DRAW GANTT CHART
    # -------------------------------------------------

    def draw_gantt(self, canvas, gantt):

        canvas.delete("all")

        if not gantt:
            return

        unit_width = 45
        x = 20
        y = 20
        height = 38

        pid_colors = {}

        for pid, start, end in gantt:

            width = max(1, end - start) * unit_width

            if pid == "IDLE":
                color = "#9CA3AF"
            else:
                if pid not in pid_colors:
                    pid_colors[pid] = self.colors[
                        len(pid_colors) % len(self.colors)
                    ]

                color = pid_colors[pid]

            canvas.create_rectangle(
                x, y,
                x + width, y + height,
                fill=color,
                outline="white",
                width=2
            )

            canvas.create_text(
                x + width / 2,
                y + height / 2,
                text=pid,
                fill="white",
                font=("Segoe UI", 9, "bold")
            )

            canvas.create_text(
                x,
                y + height + 17,
                text=str(start),
                anchor="n",
                font=("Segoe UI", 8)
            )

            x += width

        canvas.create_text(
            x,
            y + height + 17,
            text=str(gantt[-1][2]),
            anchor="n",
            font=("Segoe UI", 8)
        )

        canvas.configure(
            scrollregion=(0, 0, x + 30, 100)
        )

    # -------------------------------------------------
    # ALGORITHM COMPARISON
    # -------------------------------------------------

    def display_comparison(self, quantum):

        tab = self.tabs["COMPARE"]

        for widget in tab.winfo_children():
            widget.destroy()

        tk.Label(
            tab,
            text="ALGORITHM PERFORMANCE COMPARISON",
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", pady=10)

        columns = ("algorithm", "tat", "wt", "rt")

        table = ttk.Treeview(
            tab,
            columns=columns,
            show="headings",
            height=6
        )

        headings = {
            "algorithm": "ALGORITHM",
            "tat": "AVERAGE TAT",
            "wt": "AVERAGE WT",
            "rt": "AVERAGE RT"
        }

        for col in columns:
            table.heading(col, text=headings[col])
            table.column(col, width=170, anchor="center")

        comparison = {}

        for name, (results, _) in self.results.items():

            n = len(results)

            avg_tat = sum(r["tat"] for r in results) / n
            avg_wt = sum(r["wt"] for r in results) / n
            avg_rt = sum(r["rt"] for r in results) / n

            comparison[name] = (avg_tat, avg_wt, avg_rt)

            table.insert(
                "",
                "end",
                values=(
                    name,
                    f"{avg_tat:.2f}",
                    f"{avg_wt:.2f}",
                    f"{avg_rt:.2f}"
                )
            )

        table.pack(fill="x", pady=10)

        tk.Label(
            tab,
            text=f"Round Robin Time Quantum: {quantum}",
            bg="white",
            fg="#252B43",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=5)

        best_wt = min(comparison, key=lambda x: comparison[x][1])
        best_tat = min(comparison, key=lambda x: comparison[x][0])
        best_rt = min(comparison, key=lambda x: comparison[x][2])

        for label, algorithm in [
            ("Lowest Average Waiting Time", best_wt),
            ("Lowest Average Turnaround Time", best_tat),
            ("Lowest Average Response Time", best_rt)
        ]:
            tk.Label(
                tab,
                text=f"{label}: {algorithm}",
                bg="white",
                fg="#087443",
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w", pady=3)


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = CPUScheduler(root)

    root.mainloop()
