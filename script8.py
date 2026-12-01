
import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx


class UltimateDisasterSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(
            "AI-Powered Disaster Management Dashboard - Hackathon 3.0"
        )
        self.root.geometry("850x650")
        self.root.configure(bg="#1e293b")

        self.city_graph = nx.Graph()
        self.resources = {
            "AMBULANCES": 15,
            "FOOD PACKS": 250,
            "RESCUE TEAMS": 8
        }
        self.logs = []

        self._initialize_city_map()
        self.create_widgets()

    def _initialize_city_map(self):
        edges = [
            ("ZONE A", "ZONE B", 5),
            ("ZONE B", "ZONE C", 4),
            ("ZONE C", "ZONE D", 6),
            ("ZONE A", "ZONE D", 12),
            ("ZONE B", "ZONE E", 3),
            ("ZONE E", "ZONE D", 4),
            ("ZONE A", "HQ_BASE", 2),
            ("ZONE E", "HQ_BASE", 5)
        ]
        self.city_graph.add_weighted_edges_from(edges)

    def create_widgets(self):
        title_frame = tk.Frame(self.root, bg="#0f172a", pady=15)
        title_frame.pack(fill=tk.X)

        tk.Label(
            title_frame,
            text="CRISISFLOW AI: DISASTER RESPONSE DASHBOARD",
            fg="#38bdf8",
            bg="#0f172a",
            font=("Helvetica", 16, "bold")
        ).pack()

        tk.Label(
            title_frame,
            text="HACKATHON 3.0 | Disaster Management & Mitigation",
            fg="#94a3b8",
            bg="#0f172a",
            font=("Helvetica", 10, "italic")
        ).pack(pady=5)

        resource_frame = tk.LabelFrame(
            self.root, text="Available Resources",
            bg="#1e293b", fg="white", padx=10, pady=10
        )
        resource_frame.pack(fill=tk.X, padx=15, pady=10)

        self.resource_labels = {}
        for name, count in self.resources.items():
            label = tk.Label(
                resource_frame,
                text=f"{name}: {count}",
                bg="#1e293b",
                fg="#38bdf8",
                font=("Helvetica", 12, "bold")
            )
            label.pack(side=tk.LEFT, padx=15)
            self.resource_labels[name] = label

        form = tk.LabelFrame(
            self.root, text="Report a Disaster",
            bg="#1e293b", fg="white", padx=15, pady=10
        )
        form.pack(fill=tk.X, padx=15, pady=10)

        tk.Label(form, text="Location:", bg="#1e293b",
                 fg="white").grid(row=0, column=0, sticky="w", pady=5)

        self.location = ttk.Combobox(
            form,
            values=["ZONE A", "ZONE B", "ZONE C",
                    "ZONE D", "ZONE E"],
            state="readonly"
        )
        self.location.set("ZONE A")
        self.location.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form, text="Disaster Type:", bg="#1e293b",
                 fg="white").grid(row=1, column=0, sticky="w", pady=5)

        self.disaster_type = ttk.Combobox(
            form,
            values=["Flood", "Fire", "Earthquake", "Storm"],
            state="readonly"
        )
        self.disaster_type.set("Flood")
        self.disaster_type.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(form, text="Affected People:", bg="#1e293b",
                 fg="white").grid(row=2, column=0, sticky="w", pady=5)

        self.affected = ttk.Entry(form)
        self.affected.insert(0, "10")
        self.affected.grid(row=2, column=1, padx=10, pady=5)

        ttk.Button(
            form, text="Report Disaster",
            command=self.report_disaster
        ).grid(row=3, column=0, columnspan=2, pady=10)

        map_frame = tk.LabelFrame(
            self.root, text="City Network & Response Zones",
            bg="#1e293b", fg="white", padx=10, pady=10
        )
        map_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.map_text = tk.Text(
            map_frame, height=6, bg="#0f172a",
            fg="#a7f3d0", font=("Consolas", 10)
        )
        self.map_text.pack(fill=tk.BOTH, expand=True)

        for u, v, data in self.city_graph.edges(data=True):
            self.map_text.insert(
                tk.END,
                f"{u} <--> {v} | Distance: {data['weight']}\n"
            )
        self.map_text.config(state="disabled")

        log_frame = tk.LabelFrame(
            self.root, text="Disaster Activity Log",
            bg="#1e293b", fg="white", padx=10, pady=5
        )
        log_frame.pack(fill=tk.X, padx=15, pady=5)

        self.log_list = tk.Listbox(
            log_frame, height=4, bg="#0f172a",
            fg="white", font=("Consolas", 9)
        )
        self.log_list.pack(fill=tk.X)

    def report_disaster(self):
        location = self.location.get()
        disaster = self.disaster_type.get()

        try:
            affected = int(self.affected.get())
            if affected <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Enter a whole number greater than zero."
            )
            return

        if self.resources["RESCUE TEAMS"] <= 0:
            messagebox.showwarning(
                "No Resources",
                "No rescue teams are currently available."
            )
            return

        self.resources["RESCUE TEAMS"] -= 1
        self.resource_labels["RESCUE TEAMS"].config(
            text=f"RESCUE TEAMS: {self.resources['RESCUE TEAMS']}"
        )

        entry = (
            f"{disaster} | {location} | "
            f"{affected} affected people"
        )
        self.logs.append(entry)
        self.log_list.insert(tk.END, entry)

        messagebox.showinfo(
            "Disaster Reported",
            f"Disaster: {disaster}\n"
            f"Location: {location}\n"
            f"Affected people: {affected}\n\n"
            "One rescue team has been allocated."
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = UltimateDisasterSystemGUI(root)
    root.mainloop()
