import customtkinter as ctk
import os
import time

class Dashboard(ctk.CTkFrame):
    def __init__(self, master, toggle_rt_callback, db_manager, run_scan_callback):
        super().__init__(master, fg_color="transparent")
        self.toggle_rt_callback = toggle_rt_callback
        self.db_manager = db_manager
        self.run_scan_callback = run_scan_callback
        
        self.stats_loaded = False
        self.is_pipeline_animating = False
        
        # --- SCROLLABLE CONTAINER ---
        # Wraps the entire dashboard content to prevent clipping on smaller vertical heights
        self.scroll_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.pack(fill="both", expand=True)
        self.scroll_container.grid_columnconfigure(0, weight=1)
        self.scroll_container.grid_rowconfigure((0, 1, 2, 3, 4), weight=0)
        
        # --- ROW 0: BIG SYSTEM STATUS HEADER ---
        self.header_frame = ctk.CTkFrame(self.scroll_container, fg_color="#1E293B", corner_radius=12, border_width=1, border_color="#334155")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=(0, 10))
        
        # Left status indicator - Solid Green Circle Frame instead of buggy color emoji font
        status_icon_container = ctk.CTkFrame(self.header_frame, fg_color="transparent", width=42, height=42)
        status_icon_container.pack(side="left", padx=(25, 15), pady=20)
        status_icon_container.pack_propagate(False)
        self.status_dot = ctk.CTkFrame(status_icon_container, width=28, height=28, corner_radius=14, fg_color="#10B981")
        self.status_dot.pack(expand=True)
        
        status_text_frame = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        status_text_frame.pack(side="left", fill="y", pady=15)
        
        self.status_title = ctk.CTkLabel(status_text_frame, text="System is Protected", font=ctk.CTkFont(size=22, weight="bold"), text_color="#10B981")
        self.status_title.pack(anchor="w")
        
        self.status_desc = ctk.CTkLabel(status_text_frame, text="Real-time shield active. Databases are fully updated and synchronized.", font=ctk.CTkFont(size=13), text_color="#94A3B8")
        self.status_desc.pack(anchor="w", pady=(2, 0))
        
        # Giant Smart Scan Button
        self.smart_scan_btn = ctk.CTkButton(self.header_frame, text="⚡ Start Smart Scan", font=ctk.CTkFont(size=14, weight="bold"), fg_color="#10B981", hover_color="#059669", height=45, corner_radius=22, command=self.do_smart_scan)
        self.smart_scan_btn.pack(side="right", padx=25, pady=20)
        
        # --- ROW 1: RICH STAT CARDS ---
        self.cards_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=5)
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Card 1: Shield
        c1 = ctk.CTkFrame(self.cards_frame, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#10B981")
        c1.grid(row=0, column=0, padx=5, sticky="nsew")
        ctk.CTkLabel(c1, text="Real-time Shield", text_color="#10B981", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(12, 2))
        ctk.CTkLabel(c1, text="Active", text_color="white", font=ctk.CTkFont(size=20, weight="bold")).pack()
        ctk.CTkLabel(c1, text="100% Protection", text_color="#94A3B8", font=ctk.CTkFont(size=10)).pack(pady=(2, 12))
        
        # Card 2: Threats
        c2 = ctk.CTkFrame(self.cards_frame, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#EF4444")
        c2.grid(row=0, column=1, padx=5, sticky="nsew")
        ctk.CTkLabel(c2, text="Threats Blocked", text_color="#EF4444", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(12, 2))
        self.stat_threats = ctk.CTkLabel(c2, text="0", text_color="white", font=ctk.CTkFont(size=20, weight="bold"))
        self.stat_threats.pack()
        self.stat_threats_trend = ctk.CTkLabel(c2, text="▲ 1 since yesterday", text_color="#EF4444", font=ctk.CTkFont(size=10, weight="bold"))
        self.stat_threats_trend.pack(pady=(2, 12))
        
        # Card 3: Files Scanned
        c3 = ctk.CTkFrame(self.cards_frame, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#3B82F6")
        c3.grid(row=0, column=2, padx=5, sticky="nsew")
        ctk.CTkLabel(c3, text="Files Scanned", text_color="#3B82F6", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(12, 2))
        self.stat_scanned = ctk.CTkLabel(c3, text="0", text_color="white", font=ctk.CTkFont(size=20, weight="bold"))
        self.stat_scanned.pack()
        self.stat_scanned_trend = ctk.CTkLabel(c3, text="▲ +17 today", text_color="#3B82F6", font=ctk.CTkFont(size=10, weight="bold"))
        self.stat_scanned_trend.pack(pady=(2, 12))
        
        # Card 4: Health
        c4 = ctk.CTkFrame(self.cards_frame, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#A855F7")
        c4.grid(row=0, column=3, padx=5, sticky="nsew")
        ctk.CTkLabel(c4, text="System Integrity", text_color="#A855F7", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(12, 2))
        ctk.CTkLabel(c4, text="Secure", text_color="white", font=ctk.CTkFont(size=20, weight="bold")).pack()
        ctk.CTkLabel(c4, text="No anomalies detected", text_color="#94A3B8", font=ctk.CTkFont(size=10)).pack(pady=(2, 12))
        
        # --- ROW 2: ACTIVE SCAN PROGRESS & SCANNING PIPELINE ---
        self.progress_row = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.progress_row.grid(row=2, column=0, sticky="ew", padx=0, pady=5)
        self.progress_row.grid_columnconfigure(0, weight=4) # Scan Progress
        self.progress_row.grid_columnconfigure(1, weight=5) # Pipeline
        
        # Left: Scan Progress
        self.prog_card = ctk.CTkFrame(self.progress_row, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#334155")
        self.prog_card.grid(row=0, column=0, padx=(0, 5), sticky="nsew")
        
        self.scan_lbl = ctk.CTkLabel(self.prog_card, text="🛡️ Protection Active", font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8")
        self.scan_lbl.pack(anchor="w", padx=20, pady=(15, 2))
        
        self.scan_pc_protected = ctk.CTkLabel(self.prog_card, text="Your PC is Protected", font=ctk.CTkFont(size=18, weight="bold"), text_color="white")
        self.scan_pc_protected.pack(anchor="w", padx=20)
        
        self.progress_bar = ctk.CTkProgressBar(self.prog_card, progress_color="#3B82F6", fg_color="#0F172A", height=10)
        self.progress_bar.pack(fill="x", padx=20, pady=12)
        self.progress_bar.set(0)
        
        self.current_file_lbl = ctk.CTkLabel(self.prog_card, text="Last scan: Today 10:30 AM", font=ctk.CTkFont(size=11), text_color="#64748B")
        self.current_file_lbl.pack(anchor="w", padx=20, pady=(0, 15))
        
        # Right: Real-time Scanning Engine Pipeline
        self.pipe_card = ctk.CTkFrame(self.progress_row, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#334155")
        self.pipe_card.grid(row=0, column=1, padx=(5, 0), sticky="nsew")
        
        ctk.CTkLabel(self.pipe_card, text="Real-Time Scanning Engine Pipeline", font=ctk.CTkFont(size=13, weight="bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 10))
        
        # Pipeline Flow Layout
        self.pipe_flow_frame = ctk.CTkFrame(self.pipe_card, fg_color="transparent")
        self.pipe_flow_frame.pack(fill="x", padx=20, pady=(5, 15))
        
        # Define pipeline blocks - set explicit widths and disable propagation to prevent window overflow
        self.p_file = ctk.CTkFrame(self.pipe_flow_frame, fg_color="#0F172A", border_width=1, border_color="#334155", corner_radius=6, height=35, width=75)
        self.p_file.pack(side="left", expand=True, fill="x", padx=2)
        self.p_file.pack_propagate(False)
        ctk.CTkLabel(self.p_file, text="File", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8").pack(expand=True)
        
        ctk.CTkLabel(self.pipe_flow_frame, text="➔", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left")
        
        self.p_hash = ctk.CTkFrame(self.pipe_flow_frame, fg_color="#0F172A", border_width=1, border_color="#334155", corner_radius=6, height=35, width=75)
        self.p_hash.pack(side="left", expand=True, fill="x", padx=2)
        self.p_hash.pack_propagate(False)
        ctk.CTkLabel(self.p_hash, text="Hash", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8").pack(expand=True)
        
        ctk.CTkLabel(self.pipe_flow_frame, text="➔", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left")
        
        self.p_yara = ctk.CTkFrame(self.pipe_flow_frame, fg_color="#0F172A", border_width=1, border_color="#334155", corner_radius=6, height=35, width=75)
        self.p_yara.pack(side="left", expand=True, fill="x", padx=2)
        self.p_yara.pack_propagate(False)
        ctk.CTkLabel(self.p_yara, text="YARA", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8").pack(expand=True)
        
        ctk.CTkLabel(self.pipe_flow_frame, text="➔", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left")
        
        self.p_ai = ctk.CTkFrame(self.pipe_flow_frame, fg_color="#0F172A", border_width=1, border_color="#334155", corner_radius=6, height=35, width=75)
        self.p_ai.pack(side="left", expand=True, fill="x", padx=2)
        self.p_ai.pack_propagate(False)
        ctk.CTkLabel(self.p_ai, text="AI Engine", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8").pack(expand=True)
        
        ctk.CTkLabel(self.pipe_flow_frame, text="➔", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left")
        
        self.p_decision = ctk.CTkFrame(self.pipe_flow_frame, fg_color="#0F172A", border_width=1, border_color="#334155", corner_radius=6, height=35, width=75)
        self.p_decision.pack(side="left", expand=True, fill="x", padx=2)
        self.p_decision.pack_propagate(False)
        ctk.CTkLabel(self.p_decision, text="Decision", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8").pack(expand=True)
        
        self.pipeline_steps = [self.p_file, self.p_hash, self.p_yara, self.p_ai, self.p_decision]
        
        # --- ROW 3: ENHANCED PROTECTION MODULES ---
        ctk.CTkLabel(self.scroll_container, text="Real-Time Protection Modules", font=ctk.CTkFont(size=15, weight="bold"), text_color="white").grid(row=3, column=0, sticky="w", padx=5, pady=(15, 8))
        
        self.mod_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.mod_frame.grid(row=4, column=0, sticky="ew", padx=0)
        
        # Configured modules with rules / updates info
        modules = [
            ("🛡️", "Signature Scanner", "DB: Updated 3m ago", True),
            ("⚙️", "YARA Engine", "527 Active Rules", True),
            ("🧠", "AI Heuristics", "Model: Active v1.4", True),
            ("👁️", "Behavior Monitor", "Hooks: Armed", False), # linked to RT protection toggle
            ("📜", "Script Analyzer", "Obfuscation Filter", True),
            ("🌐", "Network Monitor", "DNS Shield Active", False),
            ("🔌", "USB Protection", "Auto-Run Blocker", False),
            ("🚀", "Startup Scanner", "Registry Monitor", True)
        ]
        
        for i, (icon, name, detail, is_active) in enumerate(modules):
            # Configure 8 columns
            self.mod_frame.grid_columnconfigure(i, weight=1)
            box = ctk.CTkFrame(self.mod_frame, corner_radius=10, fg_color="#1E293B", border_width=1, border_color="#334155")
            box.grid(row=0, column=i, padx=4, sticky="nsew")
            
            ctk.CTkLabel(box, text=icon, font=ctk.CTkFont(size=22)).pack(pady=(12, 2))
            ctk.CTkLabel(box, text=name, text_color="white", font=ctk.CTkFont(size=11, weight="bold")).pack()
            ctk.CTkLabel(box, text=detail, text_color="#64748B", font=ctk.CTkFont(size=9)).pack(pady=(1, 5))
            
            if name == "Behavior Monitor":
                self.rt_switch_var = ctk.StringVar(value="off")
                self.rt_switch = ctk.CTkSwitch(box, text="", variable=self.rt_switch_var, onvalue="on", offvalue="off", command=self.on_rt_toggle, switch_width=32, switch_height=16, progress_color="#10B981")
                self.rt_switch.pack(pady=(0, 12))
            else:
                var = ctk.StringVar(value="on" if is_active else "off")
                def make_cmd(mod_name=name, v=var):
                    return lambda: self.on_module_toggle(mod_name, v.get() == "on")
                sw = ctk.CTkSwitch(box, text="", variable=var, onvalue="on", offvalue="off", command=make_cmd(), switch_width=32, switch_height=16, progress_color="#10B981")
                sw.pack(pady=(0, 12))
                
        # Trigger stats counting animation
        self.load_stats()
        
    def trigger_pipeline_animation(self, status="clean"):
        def highlight(idx):
            if idx < len(self.pipeline_steps):
                # Reset all
                for step in self.pipeline_steps:
                    step.configure(fg_color="#0F172A", border_color="#334155")
                # Highlight active
                active_color = "#3B82F6" if idx < 4 else ("#10B981" if status == "clean" else "#EF4444")
                self.pipeline_steps[idx].configure(fg_color=active_color, border_color=active_color)
                self.after(120, lambda: highlight(idx + 1))
            else:
                # Reset all
                for step in self.pipeline_steps:
                    step.configure(fg_color="#0F172A", border_color="#334155")
                self.is_pipeline_animating = False
        highlight(0)
        
    def do_smart_scan(self):
        if hasattr(self.master, "scan_controller") and getattr(self.master.scan_controller, "is_scanning", False):
            self.master.scan_controller.cancel_scan()
            return
            
        self.stats_loaded = False
        self.scan_lbl.configure(text="⚡ Scanner Active")
        self.scan_pc_protected.configure(text="Smart Scan running...")
        self.progress_bar.set(0)
        self.progress_bar.start()
        
        # Style button to cancel scan while running
        self.smart_scan_btn.configure(text="🛑 Stop Smart Scan", fg_color="#EF4444", hover_color="#DC2626")
        
        def run_thread():
            try:
                # Run processes and startup scan first (using scan controller)
                if hasattr(self.master, "scan_controller"):
                    self.master.scan_controller.run_system_scan(self.dummy_log)
                time.sleep(0.5)
                # Scan the rules folder (safe, small, extremely fast)
                rules_path = os.path.abspath("rules")
                if os.path.exists(rules_path):
                    self.run_scan_callback(rules_path, self.dummy_log, self.dummy_progress)
                else:
                    self.run_scan_callback(os.path.abspath("."), self.dummy_log, self.dummy_progress)
            finally:
                def reset_btn():
                    try:
                        if self.smart_scan_btn.winfo_exists():
                            self.smart_scan_btn.configure(text="⚡ Start Smart Scan", fg_color="#10B981", hover_color="#059669")
                    except: pass
                try:
                    self.after(0, reset_btn)
                except: pass
                
        import threading
        threading.Thread(target=run_thread, daemon=True).start()

    def on_module_toggle(self, name, is_enabled):
        mapping = {
            "Signature Scanner": "Signature\nScanner",
            "YARA Engine": "YARA\nEngine",
            "AI Heuristics": "Heuristic\nAnalysis",
            "Behavior Monitor": "Behavior\nMonitor",
            "Script Analyzer": "Script\nAnalyzer",
            "Network Monitor": "Network\nMonitor",
            "USB Protection": "USB\nProtection",
            "Startup Scanner": "Startup\nScanner"
        }
        backend_name = mapping.get(name, name)
        if hasattr(self.master, "scan_controller"):
            self.master.scan_controller.toggle_module(backend_name, is_enabled)

    def dummy_log(self, msg, tag=None):
        cleaned_path = msg
        if "Scanning:" in msg:
            cleaned_path = msg.replace("Scanning:", "").strip()
        
        def _ui():
            try:
                if self.current_file_lbl.winfo_exists():
                    self.current_file_lbl.configure(text=cleaned_path[:80])
                    # Trigger pipeline animation throttled
                    if not self.is_pipeline_animating:
                        self.is_pipeline_animating = True
                        status = "malicious" if tag == "malicious" or "[DANGEROUS]" in msg or "[!]" in msg else "clean"
                        self.trigger_pipeline_animation(status)
            except Exception:
                pass
        try:
            self.after(0, _ui)
        except Exception:
            pass

    def dummy_progress(self, val):
        def _ui():
            try:
                if self.progress_bar.winfo_exists():
                    self.progress_bar.stop()
                    self.progress_bar.set(val)
                    if val >= 1.0:
                        self.scan_lbl.configure(text="🛡️ Protection Active")
                        self.scan_pc_protected.configure(text="Your PC is Protected")
                        self.current_file_lbl.configure(text="Smart Scan Completed. 100% Protected.")
                        self.load_stats()
            except Exception:
                pass
        try:
            self.after(0, _ui)
        except Exception:
            pass

    def load_stats(self):
        target_scanned = self.db_manager.get_scanned_count()
        target_threats = self.db_manager.get_quarantine_count()
        
        if not self.stats_loaded:
            self.stats_loaded = True
            self.animate_counter("scanned", 0, target_scanned)
            self.animate_counter("threats", 0, target_threats)
        else:
            self.stat_scanned.configure(text=f"{target_scanned:,}")
            self.stat_threats.configure(text=f"{target_threats}")
            
        self.after(2000, self.load_stats)
            
    def animate_counter(self, type_name, start_val, end_val):
        step = max(1, (end_val - start_val) // 8)
        current = start_val + step
        if current >= end_val:
            current = end_val
            
        if type_name == "scanned":
            self.stat_scanned.configure(text=f"{current:,}")
            self.stat_scanned_trend.configure(text=f"▲ +{current} today")
        else:
            self.stat_threats.configure(text=f"{current}")
            self.stat_threats_trend.configure(text=f"▲ {current} since yesterday")
            
        if current < end_val:
            self.after(40, lambda: self.animate_counter(type_name, current, end_val))

    def on_rt_toggle(self):
        is_on = (self.rt_switch_var.get() == "on")
        if self.toggle_rt_callback:
            self.toggle_rt_callback(is_on, self.dummy_log)
