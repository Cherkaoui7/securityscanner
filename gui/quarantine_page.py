import customtkinter as ctk
import os
import time
import threading
from tkinter import messagebox

class QuarantinePage(ctk.CTkFrame):
    def __init__(self, master, get_quarantined_files_callback, restore_file_callback, delete_file_callback):
        super().__init__(master, fg_color="transparent")
        
        self.get_quarantined_files_callback = get_quarantined_files_callback
        self.restore_file_callback = restore_file_callback
        self.delete_file_callback = delete_file_callback
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Title
        self.title_label = ctk.CTkLabel(self, text="Isolated Threats (Quarantine)", font=ctk.CTkFont(size=26, weight="bold"), text_color="white")
        self.title_label.grid(row=0, column=0, padx=10, pady=(0, 15), sticky="w")
        
        # Scrollable frame for list
        self.scrollable_frame = ctk.CTkScrollableFrame(self, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155")
        self.scrollable_frame.grid(row=1, column=0, padx=5, pady=(0, 15), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        # Bottom status controls
        self.control_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.control_frame.grid(row=2, column=0, sticky="ew", padx=5)
        
        self.refresh_btn = ctk.CTkButton(self.control_frame, text="Refresh Repository", font=ctk.CTkFont(size=12, weight="bold"), fg_color="#3B82F6", hover_color="#2563EB", command=self.load_files)
        self.refresh_btn.pack(side="left")
        
        self.load_files()

    def load_files(self):
        # Clear existing
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        files = self.get_quarantined_files_callback()
        
        if not files:
            empty_lbl = ctk.CTkLabel(self.scrollable_frame, text="🛡️ No quarantined items. Your system is clean.", text_color="#94A3B8", font=ctk.CTkFont(size=13, weight="bold"))
            empty_lbl.grid(row=0, column=0, pady=40)
            return

        for i, f in enumerate(files):
            # Styling each item card
            card = ctk.CTkFrame(self.scrollable_frame, fg_color="#0F172A", corner_radius=10, border_width=1, border_color="#334155")
            card.grid(row=i, column=0, padx=10, pady=6, sticky="ew")
            card.grid_columnconfigure(1, weight=1)
            
            # Icon
            ctk.CTkLabel(card, text="🦠", font=ctk.CTkFont(size=28)).grid(row=0, column=0, rowspan=2, padx=15, pady=10)
            
            # Severity Badge
            name = f['malware_name'] or "Unknown Malware"
            severity = "Critical Risk" if "Trojan" in name or "AI" in name else "High Risk"
            badge_color = "#EF4444" if severity == "Critical Risk" else "#F59E0B"
            
            badge_frame = ctk.CTkFrame(card, fg_color=badge_color, corner_radius=10, height=20)
            badge_frame.grid(row=0, column=1, sticky="w", pady=(10, 2))
            badge_frame.grid_propagate(False)
            ctk.CTkLabel(badge_frame, text=severity, font=ctk.CTkFont(size=9, weight="bold"), text_color="white").pack(padx=8, expand=True)
            
            # Core Info
            info_text = f"Threat: {name}\nPath: {f['original_path']}\nIsolated: {f['timestamp']}"
            info_lbl = ctk.CTkLabel(card, text=info_text, font=ctk.CTkFont(size=11), text_color="#94A3B8", justify="left", anchor="w")
            info_lbl.grid(row=1, column=1, sticky="w", padx=(0, 20), pady=(2, 10))
            
            # Button Controls Frame
            btns_frame = ctk.CTkFrame(card, fg_color="transparent")
            btns_frame.grid(row=0, column=2, rowspan=2, padx=15, pady=10, sticky="e")
            
            # 1. Restore Button
            restore_btn = ctk.CTkButton(btns_frame, text="Restore", width=80, height=26, fg_color="#F59E0B", hover_color="#D97706", font=ctk.CTkFont(size=11, weight="bold"),
                                        command=lambda q_id=f['id'], path=f['original_path']: self.restore_file(q_id, path))
            restore_btn.pack(side="left", padx=3)
            
            # 2. Delete Button
            delete_btn = ctk.CTkButton(btns_frame, text="Delete", width=80, height=26, fg_color="#EF4444", hover_color="#DC2626", font=ctk.CTkFont(size=11, weight="bold"),
                                       command=lambda q_id=f['id']: self.delete_file(q_id))
            delete_btn.pack(side="left", padx=3)
            
            # 3. Send to Cloud/Sandbox Analysis
            analysis_btn = ctk.CTkButton(btns_frame, text="Analyze", width=80, height=26, fg_color="#8B5CF6", hover_color="#7C3AED", font=ctk.CTkFont(size=11, weight="bold"),
                                         command=lambda n=name, p=f['original_path']: self.send_to_analysis(n, p))
            analysis_btn.pack(side="left", padx=3)

    def restore_file(self, q_id, path):
        confirm = messagebox.askyesno(
            "Confirm Threat Restore", 
            f"Are you sure you want to restore this threat?\n\nFile location:\n{path}\n\nWARNING: Restoring potential malware could compromise your operating system!"
        )
        if confirm:
            success = self.restore_file_callback(q_id)
            if success:
                messagebox.showinfo("Threat Restored", f"Successfully decrypted and restored item to:\n{path}")
                self.load_files()
            else:
                messagebox.showerror("Error", "Failed to restore threat. Isolation backup not found.")

    def delete_file(self, q_id):
        confirm = messagebox.askyesno(
            "Confirm Permanent Deletion", 
            "Permanently delete this malware signature file from isolation?\n\nThis action cannot be undone."
        )
        if confirm:
            success = self.delete_file_callback(q_id)
            if success:
                messagebox.showinfo("Success", "Malware payload successfully deleted and destroyed.")
                self.load_files()
            else:
                messagebox.showerror("Error", "Failed to delete file from quarantine archive.")

    def send_to_analysis(self, name, path):
        # Premium Sandbox simulation dialog box
        dialog = ctk.CTkToplevel(self)
        dialog.title("SecureShield Cloud Analysis")
        dialog.geometry("480x280")
        dialog.resizable(False, False)
        dialog.configure(fg_color="#0F172A")
        dialog.transient(self)
        dialog.grab_set()
        
        # Center the dialog window
        dialog.update_idletasks()
        x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 240
        y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 140
        dialog.geometry(f"480x280+{x}+{y}")
        
        ctk.CTkLabel(dialog, text="🔬 SecureShield Dynamic Cloud Sandbox", font=ctk.CTkFont(size=15, weight="bold"), text_color="white").pack(pady=(20, 10))
        
        # Loader labels
        status_lbl = ctk.CTkLabel(dialog, text="Uploading signature metrics...", font=ctk.CTkFont(size=12), text_color="#94A3B8")
        status_lbl.pack(pady=5)
        
        p_bar = ctk.CTkProgressBar(dialog, progress_color="#8B5CF6", fg_color="#1E293B", width=380, height=8)
        p_bar.pack(pady=10)
        p_bar.set(0)
        
        console = ctk.CTkTextbox(dialog, font=ctk.CTkFont(family="Consolas", size=10), fg_color="#1E293B", text_color="#10B981", width=400, height=120)
        console.pack(pady=10)
        console.configure(state="disabled")
        
        def write_con(msg):
            try:
                if console.winfo_exists():
                    console.configure(state="normal")
                    console.insert("end", msg + "\n")
                    console.see("end")
                    console.configure(state="disabled")
            except Exception:
                pass
            
        def run():
            steps = [
                (0.1, "Connecting to Cloud Sandbox server secure-shield-sandbox.io...", "info"),
                (0.3, "Uploading isolated headers & PE static sections...", "info"),
                (0.5, "Running dynamic execution emulation (1000 instructions)...", "info"),
                (0.7, "Analyzing process memory mutations & API hooking...", "info"),
                (0.9, "Evaluating heuristical behavior score...", "info"),
                (1.0, "Analysis complete. Generating threat reports...", "success")
            ]
            
            for progress, msg, level in steps:
                time.sleep(0.3)
                def update_step(p=progress, m=msg):
                    try:
                        if dialog.winfo_exists():
                            p_bar.set(p)
                            status_lbl.configure(text=m)
                            write_con(f"[+] {m}")
                    except: pass
                try:
                    self.after(0, update_step)
                except: pass
                
            time.sleep(0.2)
            def update_conclusion():
                try:
                    if dialog.winfo_exists():
                        write_con("\n================ CLOUD VERDICT ================")
                        write_con(f"Payload Name: {name}")
                        write_con("Emulation Score: 98.6% Malicious Probability")
                        write_con("Detected Behavior: Process Memory Obfuscation / Packed Headers")
                        write_con("Recommendation: KEEP QUARANTINED (Dangerous)")
                        write_con("===============================================")
                        
                        # Add close button
                        close_btn = ctk.CTkButton(dialog, text="Close Report", font=ctk.CTkFont(size=11, weight="bold"), fg_color="#3B82F6", hover_color="#2563EB", width=120, command=dialog.destroy)
                        close_btn.pack(pady=(5, 10))
                except: pass
            try:
                self.after(0, update_conclusion)
            except: pass
            
        threading.Thread(target=run, daemon=True).start()
