import psutil
import customtkinter as ctk
import csv
from datetime import datetime

class SystemMonitor(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Configuration ---
        self.title("Win11 Engineering Monitor")
        self.geometry("550x650")
        ctk.set_appearance_mode("dark")
        
        # --- Variables ---
        self.is_logging = False
        self.log_file = "system_logs.csv"
        # Initial network data for speed calculation
        self.last_net_data = psutil.net_io_counters().bytes_sent + psutil.net_io_counters().bytes_recv

        # --- UI Header ---
        self.header = ctk.CTkLabel(self, text="Hardware Telemetry", font=("Segoe UI", 26, "bold"))
        self.header.pack(pady=20)

        # --- Status Indicator ---
        self.status_label = ctk.CTkLabel(self, text="SYSTEM STATUS: NOMINAL", 
                                         font=("Segoe UI", 14, "bold"), text_color="#2ecc71")
        self.status_label.pack(pady=5)

        # --- Performance Gauges ---
        self.cpu_label = ctk.CTkLabel(self, text="CPU Usage: --%", font=("Segoe UI", 16))
        self.cpu_label.pack()
        self.cpu_bar = ctk.CTkProgressBar(self, width=400, height=15)
        self.cpu_bar.set(0)
        self.cpu_bar.pack(pady=(0, 20))

        self.ram_label = ctk.CTkLabel(self, text="RAM Usage: --%", font=("Segoe UI", 16))
        self.ram_label.pack()
        self.ram_bar = ctk.CTkProgressBar(self, width=400, height=15)
        self.ram_bar.set(0)
        self.ram_bar.pack(pady=(0, 20))

        # --- Network Label ---
        self.net_label = ctk.CTkLabel(self, text="Network: 0 KB/s", font=("Segoe UI", 16), text_color="#3498db")
        self.net_label.pack(pady=10)

        # --- Logging Toggle ---
        self.log_btn = ctk.CTkButton(self, text="Start Logging to CSV", 
                                     command=self.toggle_logging,
                                     fg_color="#2ecc71", hover_color="#27ae60")
        self.log_btn.pack(pady=10)

        # --- Process List Area ---
        self.proc_display = ctk.CTkTextbox(self, width=450, height=150, font=("Consolas", 12))
        self.proc_display.pack(pady=20)

        # Initialize CSV
        with open(self.log_file, mode='a', newline='') as f:
            writer = csv.writer(f)
            if f.tell() == 0:
                writer.writerow(["Timestamp", "CPU %", "RAM %"])

        self.refresh_data()

    def toggle_logging(self):
        self.is_logging = not self.is_logging
        if self.is_logging:
            self.log_btn.configure(text="STOP LOGGING", fg_color="#e74c3c")
        else:
            self.log_btn.configure(text="START LOGGING TO CSV", fg_color="#2ecc71")

    def refresh_data(self):
        # 1. Hardware Polling
        cpu_p = psutil.cpu_percent()
        ram_p = psutil.virtual_memory().percent
        timestamp = datetime.now().strftime("%H:%M:%S")

        # 2. Network Speed Logic
        current_net_data = psutil.net_io_counters().bytes_sent + psutil.net_io_counters().bytes_recv
        net_speed = (current_net_data - self.last_net_data) / 1024  # Convert to KB
        self.last_net_data = current_net_data

        # 3. Update Visuals
        self.cpu_label.configure(text=f"CPU Usage: {cpu_p}%")
        self.cpu_bar.set(cpu_p / 100)
        self.ram_label.configure(text=f"RAM Usage: {ram_p}%")
        self.ram_bar.set(ram_p / 100)
        self.net_label.configure(text=f"Network: {round(net_speed, 2)} KB/s")

        # 4. System Health Logic
        if cpu_p > 80 or ram_p > 90:
            self.status_label.configure(text="SYSTEM STATUS: CRITICAL OVERLOAD", text_color="#e74c3c")
        elif cpu_p > 50 or ram_p > 70:
            self.status_label.configure(text="SYSTEM STATUS: WARNING - HIGH LOAD", text_color="#f1c40f")
        else:
            self.status_label.configure(text="SYSTEM STATUS: NOMINAL", text_color="#2ecc71")

        # 5. Logging Logic
        if self.is_logging:
            with open(self.log_file, mode='a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([timestamp, cpu_p, ram_p])

        # 6. Process Table Update
        processes = [p.info for p in psutil.process_iter(['name', 'memory_percent'])]
        top_procs = sorted(processes, key=lambda x: x['memory_percent'], reverse=True)[:5]
        
        self.proc_display.delete("0.0", "end")
        self.proc_display.insert("end", f"{'PROCESS NAME':<25} | {'RAM %':<10}\n")
        self.proc_display.insert("end", "-"*40 + "\n")
        for p in top_procs:
            name = (p['name'][:20])
            mem = round(p['memory_percent'], 2)
            self.proc_display.insert("end", f"{name:<25} | {mem:<10}%\n")

        self.after(1000, self.refresh_data)

if __name__ == "__main__":
    app = SystemMonitor()
    app.mainloop()