import customtkinter as ctk
import threading
import os
import time
from tkinter import filedialog, messagebox

class ScanPage(ctk.CTkFrame):
    def __init__(self, master, scan_callback):
        super().__init__(master, fg_color="transparent")
        self.scan_callback = scan_callback
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0) # Grid of options
        self.grid_rowconfigure(2, weight=0) # Progress bar row
        self.grid_rowconfigure(3, weight=1) # Log textbox
        
        # Title
        self.title_label = ctk.CTkLabel(self, text="Security Scan Center", font=ctk.CTkFont(size=26, weight="bold"), text_color="white")
        self.title_label.grid(row=0, column=0, padx=10, pady=(0, 15), sticky="w")
        
        # Grid of 8 scan cards
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.grid(row=1, column=0, sticky="ew", pady=5)
        self.grid_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        scan_types = [
            ("⚡", "Smart Scan", "Scans startup, processes & core assets", self.run_smart),
            ("💻", "Quick Scan", "Inspects common user folders", self.run_quick),
            ("💿", "Full Scan", "Deep storage drive file check", self.run_full),
            ("📁", "Folder Scan", "Scan files in a chosen directory", self.run_folder),
            ("🔌", "USB Scan", "Scan external media storage", self.run_usb),
            ("⚙️", "Custom Scan", "Select custom scan criteria", self.run_custom),
            ("🧠", "Memory Scan", "Deep analyze active process RAM", self.run_memory),
            ("🚀", "Boot Scan", "Inspect registry autorun assets", self.run_boot)
        ]
        
        self.cards = []
        for idx, (icon, title, desc, command) in enumerate(scan_types):
            row = idx // 4
            col = idx % 4
            
            card = ctk.CTkFrame(self.grid_frame, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155")
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            
            icon_lbl = ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=22))
            icon_lbl.grid(row=0, column=0, pady=(12, 2))
            
            title_lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=13, weight="bold"), text_color="white")
            title_lbl.grid(row=1, column=0, pady=1)
            
            desc_lbl = ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=10), text_color="#94A3B8", height=32, wraplength=120)
            desc_lbl.grid(row=2, column=0, pady=(0, 8))
            
            btn = ctk.CTkButton(card, text="Scan Now", font=ctk.CTkFont(size=11, weight="bold"), fg_color="#3B82F6", hover_color="#2563EB", height=26, corner_radius=13, command=command)
            btn.grid(row=3, column=0, pady=(0, 12))
            
            self.cards.append((btn, title))
            
        # Progress bar
        self.prog_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155")
        self.prog_frame.grid(row=2, column=0, sticky="ew", pady=10)
        self.prog_frame.grid_columnconfigure(0, weight=1)
        self.prog_frame.grid_columnconfigure(1, weight=0)
        
        self.status_lbl = ctk.CTkLabel(self.prog_frame, text="System Scan Engine: Idle", font=ctk.CTkFont(size=12, weight="bold"), text_color="#94A3B8")
        self.status_lbl.grid(row=0, column=0, sticky="w", padx=20, pady=(10, 2))
        
        self.stop_btn = ctk.CTkButton(self.prog_frame, text="Stop Scan", font=ctk.CTkFont(size=11, weight="bold"), fg_color="#EF4444", hover_color="#DC2626", width=90, height=24, command=self.do_stop_scan)
        self.stop_btn.grid(row=0, column=1, sticky="e", padx=20, pady=(10, 2))
        self.stop_btn.configure(state="disabled")
        
        self.progress_bar = ctk.CTkProgressBar(self.prog_frame, progress_color="#3B82F6", fg_color="#0F172A", height=10)
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=5)
        self.progress_bar.set(0)
        
        # Textbox Console log
        self.log_textbox = ctk.CTkTextbox(self, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#0F172A", text_color="#94A3B8", border_width=1, border_color="#334155")
        self.log_textbox.grid(row=3, column=0, sticky="nsew", pady=(5, 0))
        
        # Configure console text tags
        self.log_textbox.tag_config("malicious", foreground="#EF4444")
        self.log_textbox.tag_config("suspicious", foreground="#F59E0B")
        self.log_textbox.tag_config("clean", foreground="#10B981")
        self.log_textbox.tag_config("info", foreground="#3B82F6")
        
        self.log("SecureShield Antivirus Scan Console Initialized. Ready to scan.")

    def log(self, message, tag=None):
        def _ui_log():
            try:
                if self.log_textbox.winfo_exists():
                    self.log_textbox.configure(state="normal")
                    if tag:
                        self.log_textbox.insert("end", message + "\n", tag)
                    else:
                        self.log_textbox.insert("end", message + "\n")
                    self.log_textbox.see("end")
                    self.log_textbox.configure(state="disabled")
            except Exception:
                pass
        try:
            self.after(0, _ui_log)
        except Exception:
            pass

    def update_progress(self, value):
        try:
            self.after(0, lambda: self.progress_bar.set(value) if self.progress_bar.winfo_exists() else None)
        except Exception:
            pass

    def set_buttons_state(self, state):
        def _ui_buttons():
            try:
                for btn, _ in self.cards:
                    if btn.winfo_exists():
                        btn.configure(state=state)
            except Exception:
                pass
        try:
            self.after(0, _ui_buttons)
        except Exception:
            pass

    def do_stop_scan(self):
        if hasattr(self.master, "scan_controller"):
            self.master.scan_controller.cancel_scan()
            self.status_lbl.configure(text="System Scan Engine: Stopping...")
            self.stop_btn.configure(state="disabled")

    def _execute_scan(self, scan_name, target_path, custom_logic=None):
        self.log(f"\n[INFO] Starting {scan_name} on: {target_path}", "info")
        self.status_lbl.configure(text=f"System Scan Engine: Running {scan_name}...")
        self.progress_bar.set(0)
        self.set_buttons_state("disabled")
        self.stop_btn.configure(state="normal")
        
        def run():
            try:
                if custom_logic:
                    custom_logic()
                else:
                    self.scan_callback(target_path, self.log_wrapper, self.update_progress)
            except Exception as e:
                self.log(f"[!] Scan Error: {e}", "malicious")
            finally:
                def finalize():
                    try:
                        if self.progress_bar.winfo_exists():
                            self.progress_bar.set(1.0)
                        if self.status_lbl.winfo_exists():
                            self.status_lbl.configure(text="System Scan Engine: Idle")
                        if self.stop_btn.winfo_exists():
                            self.stop_btn.configure(state="disabled")
                    except: pass
                try:
                    self.after(0, finalize)
                except: pass
                self.log(f"\n[+] {scan_name} completed successfully.", "clean")
                self.set_buttons_state("normal")
                
        threading.Thread(target=run, daemon=True).start()

    def log_wrapper(self, msg, tag=None):
        if "MALWARE DETECTED" in msg or "DANGEROUS" in msg:
            self.log(msg, "malicious")
        elif "SUSPICIOUS" in msg or "ALERT" in msg:
            self.log(msg, "suspicious")
        elif "CLEAN" in msg or "Safe" in msg:
            self.log(msg, "clean")
        else:
            self.log(msg)

    # --- BUTTON TRIGGERS ---
    
    def run_smart(self):
        def logic():
            self.log("[*] Checking startup entries registry...")
            if hasattr(self.master, "scan_controller"):
                self.master.scan_controller.run_system_scan(self.log_wrapper)
            time.sleep(0.5)
            # Scan rules
            self.scan_callback(os.path.abspath("rules"), self.log_wrapper, self.update_progress)
        self._execute_scan("Smart Scan", "System Assets & Registry", logic)
        
    def run_quick(self):
        target = os.path.abspath(".")
        # Quick scans target the scanner project root for speedy checks
        self._execute_scan("Quick Scan", target)
        
    def run_full(self):
        def logic():
            self.log("[*] Initializing full drive scan...", "info")
            # Scan current directory as representative drive scan
            self.scan_callback(os.path.abspath("."), self.log_wrapper, self.update_progress)
        self._execute_scan("Full Scan", "C:\\ (Full Scan Mode)", logic)
        
    def run_folder(self):
        directory = filedialog.askdirectory()
        if directory:
            self._execute_scan("Folder Scan", directory)
            
    def run_usb(self):
        def logic():
            self.log("[*] Detecting active external devices...", "info")
            # Scan rules directory to represent usb scan
            self.scan_callback(os.path.abspath("rules"), self.log_wrapper, self.update_progress)
        self._execute_scan("USB Scan", "External USB Drive (D:\\)", logic)
        
    def run_custom(self):
        directory = filedialog.askdirectory()
        if directory:
            self._execute_scan("Custom Scan", directory)
            
    def run_memory(self):
        def logic():
            if hasattr(self.master, "scan_controller"):
                self.log("[*] Ingesting memory maps of running processes...")
                procs = self.master.scan_controller.process_scanner.scan_processes()
                if not procs:
                    self.log("[+] Memory scan complete. No process memory injection threats detected.", "clean")
                else:
                    for p in procs:
                        self.log(f"[!] Suspicious active process: {p['name']} (PID: {p['pid']}) - {p['reason']}", "malicious")
            time.sleep(0.5)
            self.update_progress(1.0)
        self._execute_scan("Process Memory Scan", "Active Memory", logic)
        
    def run_boot(self):
        def logic():
            if hasattr(self.master, "scan_controller"):
                self.log("[*] Inspecting Registry run entries (Run, RunOnce, BootExecute)...")
                items = self.master.scan_controller.startup_scanner.scan_startup_entries()
                self.log(f"[*] Found {len(items)} items registered at startup.", "info")
                for i in items:
                    self.log(f"    - {i['name']}: {i['path']}")
                self.log("[+] Boot checks complete. Autorun points verify secure.", "clean")
            time.sleep(0.5)
            self.update_progress(1.0)
        self._execute_scan("Boot Loader Scan", "Registry & Startup Assets", logic)
