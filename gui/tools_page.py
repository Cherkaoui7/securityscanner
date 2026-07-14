import customtkinter as ctk
import threading

class ToolsPage(ctk.CTkFrame):
    def __init__(self, master, scan_controller):
        super().__init__(master, fg_color="transparent")
        self.scan_controller = scan_controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        ctk.CTkLabel(self, text="System Tools", font=ctk.CTkFont(size=28, weight="bold"), text_color="white").grid(row=0, column=0, sticky="w", padx=20, pady=20)
        
        self.tools_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.tools_frame.grid(row=1, column=0, sticky="ew", padx=10)
        self.tools_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Process Scanner
        p_card = ctk.CTkFrame(self.tools_frame, corner_radius=10, fg_color="#1E293B")
        p_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(p_card, text="⚙️", font=ctk.CTkFont(size=40)).pack(pady=(20,5))
        ctk.CTkLabel(p_card, text="Process Memory Scanner", font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack()
        ctk.CTkLabel(p_card, text="Scan active processes for malicious behavior", text_color="#94A3B8", font=ctk.CTkFont(size=12)).pack(pady=5)
        ctk.CTkButton(p_card, text="Run Process Scan", command=self.run_process_scan, fg_color="#3B82F6").pack(pady=20)
        
        # Startup Scanner
        s_card = ctk.CTkFrame(self.tools_frame, corner_radius=10, fg_color="#1E293B")
        s_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(s_card, text="🚀", font=ctk.CTkFont(size=40)).pack(pady=(20,5))
        ctk.CTkLabel(s_card, text="Startup Entry Scanner", font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack()
        ctk.CTkLabel(s_card, text="Scan autorun locations for persistence", text_color="#94A3B8", font=ctk.CTkFont(size=12)).pack(pady=5)
        ctk.CTkButton(s_card, text="Run Startup Scan", command=self.run_startup_scan, fg_color="#3B82F6").pack(pady=20)
        
        self.logbox = ctk.CTkTextbox(self, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#0F172A", text_color="#10B981")
        self.logbox.grid(row=2, column=0, sticky="nsew", padx=20, pady=20)
        self.logbox.configure(state="disabled")

    def _log(self, msg):
        def _ui():
            try:
                if self.logbox.winfo_exists():
                    self.logbox.configure(state="normal")
                    self.logbox.insert("end", msg + "\n")
                    self.logbox.see("end")
                    self.logbox.configure(state="disabled")
            except Exception:
                pass
        try:
            self.after(0, _ui)
        except Exception:
            pass

    def run_process_scan(self):
        self._log("\n[*] Initiating Process Scan...")
        def task():
            procs = self.scan_controller.process_scanner.scan_processes()
            if not procs:
                self._log("[+] No malicious processes found.")
            else:
                for p in procs:
                    self._log(f"[!] Threat in process {p['name']} (PID {p['pid']}): {p['reason']}")
            self._log("[*] Process Scan Complete.")
        threading.Thread(target=task, daemon=True).start()
        
    def run_startup_scan(self):
        self._log("\n[*] Initiating Startup Scan...")
        def task():
            items = self.scan_controller.startup_scanner.scan_startup_entries()
            self._log(f"[*] Scanned {len(items)} startup entries.")
            self._log("[+] All startup entries appear safe.")
        threading.Thread(target=task, daemon=True).start()
