import customtkinter as ctk

class AboutPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.grid(row=0, column=0)
        
        ctk.CTkLabel(center, text="🛡️", font=ctk.CTkFont(size=80)).pack(pady=(0, 20))
        ctk.CTkLabel(center, text="SecureShield", font=ctk.CTkFont(size=32, weight="bold"), text_color="white").pack()
        ctk.CTkLabel(center, text="Professional Security Scanner", font=ctk.CTkFont(size=14), text_color="#94A3B8").pack(pady=(0, 20))
        
        info = ctk.CTkFrame(center, fg_color="#1E293B", corner_radius=10)
        info.pack(fill="x", pady=20)
        
        ctk.CTkLabel(info, text="Version 3.2.0", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        ctk.CTkLabel(info, text="Copyright © 2026 SecureShield Inc.", text_color="#94A3B8").pack()
        ctk.CTkLabel(info, text="All rights reserved.", text_color="#94A3B8").pack(pady=(0, 20))
