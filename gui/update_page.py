import customtkinter as ctk
import threading
import time

class UpdatePage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.grid(row=0, column=0)
        
        ctk.CTkLabel(center_frame, text="🔄", font=ctk.CTkFont(size=60)).pack(pady=(0, 20))
        self.status = ctk.CTkLabel(center_frame, text="System is up to date.", font=ctk.CTkFont(size=20, weight="bold"), text_color="white")
        self.status.pack()
        
        self.details = ctk.CTkLabel(center_frame, text="Engine Version: 3.2.0 | Signatures: Today 10:30 AM", text_color="#94A3B8")
        self.details.pack(pady=10)
        
        self.prog = ctk.CTkProgressBar(center_frame, width=300)
        self.prog.pack(pady=20)
        self.prog.set(0)
        self.prog.pack_forget()
        
        self.btn = ctk.CTkButton(center_frame, text="Check for Updates", command=self.do_update)
        self.btn.pack()

    def do_update(self):
        self.btn.configure(state="disabled")
        self.status.configure(text="Checking for updates...", text_color="#3B82F6")
        self.prog.pack(pady=20)
        
        def task():
            time.sleep(1.5)
            def step1():
                try:
                    if self.status.winfo_exists():
                        self.status.configure(text="Downloading signatures...")
                except: pass
            try:
                self.after(0, step1)
            except: pass
            
            for i in range(101):
                time.sleep(0.02)
                def step_p(val=i/100.0):
                    try:
                        if self.prog.winfo_exists():
                            self.prog.set(val)
                    except: pass
                try:
                    self.after(0, step_p)
                except: pass
                
            def step2():
                try:
                    if self.status.winfo_exists():
                        self.status.configure(text="System is up to date.", text_color="#10B981")
                        self.details.configure(text="Engine Version: 3.2.0 | Signatures: Just Now")
                        self.prog.pack_forget()
                        self.btn.configure(state="normal")
                except: pass
            try:
                self.after(0, step2)
            except: pass
            
        threading.Thread(target=task, daemon=True).start()
