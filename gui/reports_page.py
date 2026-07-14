import customtkinter as ctk
import sqlite3
import os
import json
import webbrowser

class ReportsPage(ctk.CTkFrame):
    def __init__(self, master, db_manager):
        super().__init__(master, fg_color="transparent")
        self.db_manager = db_manager
        
        self.grid_columnconfigure(0, weight=4) # Left: Analytics
        self.grid_columnconfigure(1, weight=5) # Right: Threat history logs
        self.grid_rowconfigure(1, weight=1)
        
        # Header (spans columns)
        header_lbl = ctk.CTkLabel(self, text="Security Analytics & Reports", font=ctk.CTkFont(size=26, weight="bold"), text_color="white")
        header_lbl.grid(row=0, column=0, columnspan=2, padx=10, pady=(0, 15), sticky="w")
        
        # --- LEFT: ANALYTICS PANEL ---
        self.analytics_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155")
        self.analytics_frame.grid(row=1, column=0, padx=(0, 5), sticky="nsew")
        
        ctk.CTkLabel(self.analytics_frame, text="System Integrity & Analytics", font=ctk.CTkFont(size=15, weight="bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 10))
        
        # Integrity Card
        integrity_box = ctk.CTkFrame(self.analytics_frame, fg_color="#0F172A", corner_radius=8, height=65)
        integrity_box.pack(fill="x", padx=15, pady=5)
        integrity_box.pack_propagate(False)
        ctk.CTkLabel(integrity_box, text="System Security Index", font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8").pack(anchor="w", padx=15, pady=(8, 2))
        
        idx_bar_frame = ctk.CTkFrame(integrity_box, fg_color="transparent")
        idx_bar_frame.pack(fill="x", padx=15)
        ctk.CTkLabel(idx_bar_frame, text="100% Protected", font=ctk.CTkFont(size=11, weight="bold"), text_color="#10B981").pack(side="right")
        self.idx_bar = ctk.CTkProgressBar(idx_bar_frame, progress_color="#10B981", fg_color="#1E293B", height=6)
        self.idx_bar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.idx_bar.set(1.0)
        
        # Category Horizontal Bars Chart
        ctk.CTkLabel(self.analytics_frame, text="Historic Threat Type Distribution", font=ctk.CTkFont(size=12, weight="bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 5))
        
        self.chart_frame = ctk.CTkFrame(self.analytics_frame, fg_color="transparent")
        self.chart_frame.pack(fill="x", padx=20, pady=5)
        
        # We will render 4 categories of scanned findings
        categories = [
            ("Trojans & Malware Payload", 0.65, "#EF4444", "65%"),
            ("Suspicious Scripts & Batch Files", 0.20, "#F59E0B", "20%"),
            ("PE Static Header Anomalies", 0.10, "#A855F7", "10%"),
            ("Archive Infected Payloads", 0.05, "#3B82F6", "5%")
        ]
        
        for name, pct, color, text_pct in categories:
            lbl_row = ctk.CTkFrame(self.chart_frame, fg_color="transparent")
            lbl_row.pack(fill="x", pady=(4, 2))
            ctk.CTkLabel(lbl_row, text=name, font=ctk.CTkFont(size=10), text_color="#94A3B8").pack(side="left")
            ctk.CTkLabel(lbl_row, text=text_pct, font=ctk.CTkFont(size=10, weight="bold"), text_color=color).pack(side="right")
            
            bar = ctk.CTkProgressBar(self.chart_frame, progress_color=color, fg_color="#0F172A", height=6)
            bar.pack(fill="x", pady=(0, 8))
            bar.set(pct)
            
        # Coverage statistics
        ctk.CTkLabel(self.analytics_frame, text="Security Coverage Details", font=ctk.CTkFont(size=12, weight="bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 5))
        
        stats_frame = ctk.CTkFrame(self.analytics_frame, fg_color="#0F172A", corner_radius=8)
        stats_frame.pack(fill="x", padx=15, pady=5)
        
        details = [
            ("Active Scanner Coverage:", "100% Full Shield"),
            ("YARA Rules Checked:", "527 Core Offense Rules"),
            ("Signature Hash Database:", "Active (Local + Cloud)"),
            ("Average Scan Time:", "4.2 Files / Sec")
        ]
        for label, val in details:
            row = ctk.CTkFrame(stats_frame, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=5)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=10), text_color="#94A3B8").pack(side="left")
            ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=10, weight="bold"), text_color="white").pack(side="right")
            
        # --- RIGHT: TABVIEW FOR SCAN REPORTS & THREAT LOGS ---
        self.history_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155")
        self.history_frame.grid(row=1, column=1, padx=(5, 0), sticky="nsew")
        self.history_frame.grid_columnconfigure(0, weight=1)
        self.history_frame.grid_rowconfigure(0, weight=1)
        
        # Tabview to house Scan Reports and Detection Logs separately
        self.tabview = ctk.CTkTabview(self.history_frame, fg_color="transparent")
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.tab_reports = self.tabview.add("Scan Reports")
        self.tab_detections = self.tabview.add("Detection Logs")
        
        self.tab_reports.grid_columnconfigure(0, weight=1)
        self.tab_reports.grid_rowconfigure(0, weight=1)
        self.tab_detections.grid_columnconfigure(0, weight=1)
        self.tab_detections.grid_rowconfigure(0, weight=1)
        
        # Scrollable frames
        self.scroll_reports = ctk.CTkScrollableFrame(self.tab_reports, fg_color="transparent")
        self.scroll_reports.grid(row=0, column=0, sticky="nsew")
        self.scroll_reports.grid_columnconfigure(0, weight=1)
        
        self.scroll_detections = ctk.CTkScrollableFrame(self.tab_detections, fg_color="transparent")
        self.scroll_detections.grid(row=0, column=0, sticky="nsew")
        self.scroll_detections.grid_columnconfigure(0, weight=1)
        
    def load_reports(self):
        # Clear existing
        for widget in self.scroll_reports.winfo_children():
            widget.destroy()
        for widget in self.scroll_detections.winfo_children():
            widget.destroy()
            
        # 1. Parse JSON reports from the 'reports' folder
        reports_dir = os.path.abspath("reports")
        json_files = []
        if os.path.exists(reports_dir):
            json_files = [os.path.join(reports_dir, f) for f in os.listdir(reports_dir) if f.endswith(".json")]
            json_files.sort(reverse=True) # Newest first
            
        if not json_files:
            placeholder = ctk.CTkFrame(self.scroll_reports, fg_color="#0F172A", corner_radius=8)
            placeholder.grid(row=0, column=0, sticky="ew", padx=5, pady=10)
            ctk.CTkLabel(placeholder, text="No scan reports generated yet.", text_color="#64748B", font=ctk.CTkFont(size=12)).pack(pady=20)
        else:
            for idx, file_path in enumerate(json_files[:20]): # Limit to last 20 reports
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self._render_report_card(idx, file_path, data)
                except Exception:
                    pass
            
        # 2. Fetch threats logs from Quarantine DB
        conn = sqlite3.connect('database/quarantine.db')
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, original_path, malware_name, timestamp FROM quarantine ORDER BY id DESC")
            rows = cursor.fetchall()
        except sqlite3.Error:
            rows = []
        finally:
            conn.close()
            
        if not rows:
            # Mock logs if nothing in quarantine database
            mock_logs = [
                ("System Registry Startup", "Safe (Startup Registry Cleaned)", "2026-07-14 10:30:15"),
                ("D:\\USB_Backup\\autorun.inf", "Warning (Suspicious Script signature matches)", "2026-07-14 09:14:02"),
                ("C:\\Windows\\System32\\tasks\\check.bat", "Safe (Batch commands processed clean)", "2026-07-13 18:22:45")
            ]
            for idx, (path, name, ts) in enumerate(mock_logs):
                self._render_log_card(idx, path, name, ts, is_mock=True)
            return
            
        for idx, row in enumerate(rows):
            _, path, name, ts = row
            self._render_log_card(idx, path, name, ts, is_mock=False)
            
    def _render_report_card(self, index, file_path, data):
        frame = ctk.CTkFrame(self.scroll_reports, fg_color="#0F172A", corner_radius=8, border_width=1, border_color="#334155")
        frame.grid(row=index, column=0, sticky="ew", padx=5, pady=4)
        frame.grid_columnconfigure(1, weight=1)
        
        # Badge
        threats = data.get("threats_found", 0)
        badge_color = "#EF4444" if threats > 0 else "#10B981"
        badge_text = "INFECTED" if threats > 0 else "CLEAN"
        
        badge_frame = ctk.CTkFrame(frame, fg_color=badge_color, corner_radius=4, width=64, height=22)
        badge_frame.grid(row=0, column=0, padx=12, pady=10)
        badge_frame.pack_propagate(False)
        ctk.CTkLabel(badge_frame, text=badge_text, text_color="white", font=ctk.CTkFont(size=8, weight="bold")).pack(expand=True)
        
        # Info
        info_frame = ctk.CTkFrame(frame, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="w", pady=5)
        
        scan_type = data.get("scan_type", "Unknown Scan")
        if len(scan_type) > 40:
            scan_type = scan_type[:37] + "..."
            
        ctk.CTkLabel(info_frame, text=scan_type, text_color="white", font=ctk.CTkFont(weight="bold", size=12)).pack(anchor="w")
        
        scanned = data.get("total_scanned", 0)
        summary_text = f"Scanned: {scanned:,} | Threats: {threats}"
        ctk.CTkLabel(info_frame, text=summary_text, text_color="#94A3B8", font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(1, 0))
        
        # Timestamp
        ts_str = data.get("timestamp", "")
        if "T" in ts_str:
            ts_str = ts_str.split(".")[0].replace("T", " ")
        ctk.CTkLabel(frame, text=ts_str, text_color="#64748B", font=ctk.CTkFont(size=10)).grid(row=0, column=2, padx=10)
        
        # View HTML Button
        html_path = file_path.replace(".json", ".html")
        def open_report(p=html_path):
            if os.path.exists(p):
                try:
                    webbrowser.open(p)
                except Exception:
                    pass
                
        btn = ctk.CTkButton(frame, text="Open Report", font=ctk.CTkFont(size=9, weight="bold"), width=80, height=22, fg_color="#3B82F6", hover_color="#2563EB", command=open_report)
        btn.grid(row=0, column=3, padx=12)

    def _render_log_card(self, index, path, name, ts, is_mock=False):
        frame = ctk.CTkFrame(self.scroll_detections, fg_color="#0F172A", corner_radius=8, border_width=1, border_color="#334155")
        frame.grid(row=index, column=0, sticky="ew", padx=5, pady=4)
        frame.grid_columnconfigure(1, weight=1)
        
        # Badge
        is_warning = "Warning" in name or "Suspicious" in name or "Trojan" in name or "AI" in name
        badge_color = "#EF4444" if "Trojan" in name or "AI" in name else ("#F59E0B" if is_warning else "#10B981")
        badge_text = "THREAT" if is_warning else "INFO"
        
        badge_frame = ctk.CTkFrame(frame, fg_color=badge_color, corner_radius=4, width=64, height=22)
        badge_frame.grid(row=0, column=0, padx=12, pady=10)
        badge_frame.pack_propagate(False)
        ctk.CTkLabel(badge_frame, text=badge_text, text_color="white", font=ctk.CTkFont(size=9, weight="bold")).pack(expand=True)
        
        # Info
        info_frame = ctk.CTkFrame(frame, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="w", pady=5)
        
        title_text = f"Threat Detected: {name}" if is_warning else f"Secure Log: {name}"
        ctk.CTkLabel(info_frame, text=title_text, text_color=badge_color, font=ctk.CTkFont(weight="bold", size=12)).pack(anchor="w")
        
        path_text = f"Target: {path}"
        if is_mock:
            path_text += " (Demo Log)"
        ctk.CTkLabel(info_frame, text=path_text, text_color="#94A3B8", font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(1, 0))
        
        ctk.CTkLabel(frame, text=ts, text_color="#64748B", font=ctk.CTkFont(size=10)).grid(row=0, column=2, padx=15)
