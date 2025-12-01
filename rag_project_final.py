import tkinter as tk
from tkinter import messagebox, ttk
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ModernRAGSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Project: Resource Allocation Graph Simulator")
        self.root.geometry("1100x700")
        self.root.configure(bg="#2c3e50") # Dark background for app frame

        # --- Data Structures ---
        self.graph = nx.DiGraph()
        self.processes = set()
        self.resources = set()

        # --- UI LAYOUT ---
        
        # 1. Title Header
        header = tk.Frame(root, bg="#34495e", height=50)
        header.pack(fill=tk.X)
        lbl_title = tk.Label(header, text="Deadlock Detection Simulator", font=("Helvetica", 18, "bold"), fg="white", bg="#34495e")
        lbl_title.pack(pady=10)

        # 2. Main Container
        main_frame = tk.Frame(root, bg="#ecf0f1")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- LEFT SIDEBAR (Controls) ---
        control_panel = tk.Frame(main_frame, width=300, bg="white", relief=tk.RAISED, borderwidth=1)
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # Section A: Add Nodes
        lbl_frame_nodes = tk.LabelFrame(control_panel, text="1. Create Nodes", font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        lbl_frame_nodes.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(lbl_frame_nodes, text="Node Name (e.g. P1, R1):", bg="white").pack(anchor="w")
        self.entry_node = ttk.Entry(lbl_frame_nodes)
        self.entry_node.pack(fill=tk.X, pady=5)

        btn_grid = tk.Frame(lbl_frame_nodes, bg="white")
        btn_grid.pack(fill=tk.X)
        tk.Button(btn_grid, text="+ Process", command=self.add_process, bg="#3498db", fg="white", width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_grid, text="+ Resource", command=self.add_resource, bg="#e74c3c", fg="white", width=10).pack(side=tk.RIGHT, padx=2)

        # Section B: Add Edges
        lbl_frame_edges = tk.LabelFrame(control_panel, text="2. Connections", font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        lbl_frame_edges.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(lbl_frame_edges, text="Process Name:", bg="white").pack(anchor="w")
        self.entry_proc = ttk.Entry(lbl_frame_edges)
        self.entry_proc.pack(fill=tk.X, pady=2)

        tk.Label(lbl_frame_edges, text="Resource Name:", bg="white").pack(anchor="w")
        self.entry_res = ttk.Entry(lbl_frame_edges)
        self.entry_res.pack(fill=tk.X, pady=2)

        tk.Button(lbl_frame_edges, text="Request (Process -> Resource)", command=self.add_request, bg="#95a5a6", fg="white").pack(fill=tk.X, pady=5)
        tk.Button(lbl_frame_edges, text="Allocate (Resource -> Process)", command=self.allocate_resource, bg="#7f8c8d", fg="white").pack(fill=tk.X, pady=2)

        # Section C: Actions
        lbl_frame_action = tk.LabelFrame(control_panel, text="3. Simulation", font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        lbl_frame_action.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(lbl_frame_action, text="DETECT DEADLOCK", command=self.check_deadlock, bg="#27ae60", fg="white", font=("Arial", 11, "bold"), height=2).pack(fill=tk.X, pady=5)
        tk.Button(lbl_frame_action, text="Reset / Clear All", command=self.reset_graph, bg="#c0392b", fg="white").pack(fill=tk.X, pady=5)

        # Logs
        tk.Label(control_panel, text="Activity Log:", bg="white", font=("Arial", 9, "bold")).pack(anchor="w", padx=10)
        self.log_box = tk.Text(control_panel, height=8, width=30, font=("Consolas", 9), bg="#f8f9fa")
        self.log_box.pack(padx=10, pady=5)

        # --- RIGHT SIDE (Graph Visualization) ---
        self.canvas_frame = tk.Frame(main_frame, bg="white", relief=tk.SUNKEN, borderwidth=1)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Matplotlib Figure
        self.fig, self.ax = plt.subplots(figsize=(6, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.reset_graph() # Init empty graph

    # --- LOGIC FUNCTIONS ---
    def log(self, msg):
        self.log_box.insert(tk.END, f">> {msg}\n")
        self.log_box.see(tk.END)

    def add_process(self):
        name = self.entry_node.get().strip()
        if name and name not in self.graph.nodes:
            self.processes.add(name)
            self.graph.add_node(name)
            self.log(f"Process '{name}' added.")
            self.entry_node.delete(0, tk.END)
            self.draw_graph()

    def add_resource(self):
        name = self.entry_node.get().strip()
        if name and name not in self.graph.nodes:
            self.resources.add(name)
            self.graph.add_node(name)
            self.log(f"Resource '{name}' added.")
            self.entry_node.delete(0, tk.END)
            self.draw_graph()

    def add_request(self):
        p, r = self.entry_proc.get().strip(), self.entry_res.get().strip()
        if p in self.processes and r in self.resources:
            self.graph.add_edge(p, r)
            self.log(f"Request: {p} wants {r}")
            self.draw_graph()
        else:
            messagebox.showerror("Error", "Check Process/Resource Names")

    def allocate_resource(self):
        p, r = self.entry_proc.get().strip(), self.entry_res.get().strip()
        if p in self.processes and r in self.resources:
            # Single instance check
            if self.graph.out_degree(r) > 0:
                messagebox.showwarning("Busy", f"Resource {r} is already held!")
                return
            self.graph.add_edge(r, p)
            self.log(f"Allocated: {r} given to {p}")
            self.draw_graph()
        else:
            messagebox.showerror("Error", "Check Process/Resource Names")

    def check_deadlock(self):
        try:
            cycles = list(nx.simple_cycles(self.graph))
            if cycles:
                c = cycles[0]
                self.log(f"DEADLOCK: {c}")
                messagebox.showerror("DEADLOCK DETECTED!", f"Cycle Found:\n{' -> '.join(c)} -> {c[0]}")
                self.draw_graph(highlight=c)
            else:
                self.log("System is Safe.")
                messagebox.showinfo("Safe", "No Deadlock Detected.")
                self.draw_graph()
        except:
            pass

    def reset_graph(self):
        self.graph.clear()
        self.processes.clear()
        self.resources.clear()
        self.log("System Reset.")
        self.draw_graph()

    def draw_graph(self, highlight=None):
        self.ax.clear()
        if self.graph.number_of_nodes() == 0:
            self.ax.text(0.5, 0.5, "Add Processes & Resources\nto start simulation", 
                         ha='center', va='center', fontsize=12, color='gray')
            self.ax.axis('off')
            self.canvas.draw()
            return

        # Layout
        pos = nx.circular_layout(self.graph) if len(self.graph.nodes) < 6 else nx.kamada_kawai_layout(self.graph)

        # Colors
        node_colors = []
        for n in self.graph.nodes:
            if n in self.processes: node_colors.append('#3498db') # Blue for Process
            else: node_colors.append('#e74c3c') # Red for Resource

        # Draw Nodes
        nx.draw_networkx_nodes(self.graph, pos, ax=self.ax, node_color=node_colors, node_size=2000, alpha=0.9)
        nx.draw_networkx_labels(self.graph, pos, ax=self.ax, font_color="white", font_weight="bold")

        # Draw Edges (Normal)
        edge_colors = ['#2c3e50'] * len(self.graph.edges())
        width = [2] * len(self.graph.edges())

        # Highlight Deadlock Edges
        if highlight:
            edges = list(self.graph.edges())
            for i, (u, v) in enumerate(edges):
                if u in highlight and v in highlight:
                    edge_colors[i] = '#f1c40f' # Yellow/Gold for Deadlock
                    width[i] = 4

        nx.draw_networkx_edges(self.graph, pos, ax=self.ax, edge_color=edge_colors, width=width, arrowsize=25, arrowstyle='-|>')

        self.ax.set_title("Resource Allocation Graph", fontsize=14)
        self.ax.axis('off')
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernRAGSimulator(root)
    root.mainloop()






