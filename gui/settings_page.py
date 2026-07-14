import customtkinter as ctk

class SettingsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        ctk.CTkLabel(self, text="Settings", font=ctk.CTkFont(size=28, weight="bold"), text_color="white").grid(row=0, column=0, sticky="w", padx=20, pady=20)
        
        form = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10)
        form.grid(row=1, column=0, sticky="nsew", padx=20)
        
        # Appearance
        ctk.CTkLabel(form, text="Appearance", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        self.theme_var = ctk.StringVar(value="Dark")
        ctk.CTkOptionMenu(form, variable=self.theme_var, values=["Dark", "System", "Light"], command=self.change_theme).grid(row=1, column=0, sticky="w", padx=20)
        
        # Notifications
        ctk.CTkLabel(form, text="Notifications", font=ctk.CTkFont(size=18, weight="bold")).grid(row=2, column=0, sticky="w", padx=20, pady=(30, 10))
        self.notif_var = ctk.StringVar(value="on")
        ctk.CTkSwitch(form, text="Enable Desktop Notifications", variable=self.notif_var, onvalue="on", offvalue="off").grid(row=3, column=0, sticky="w", padx=20)
        
        # Data Sharing
        ctk.CTkLabel(form, text="Privacy", font=ctk.CTkFont(size=18, weight="bold")).grid(row=4, column=0, sticky="w", padx=20, pady=(30, 10))
        self.telemetry_var = ctk.StringVar(value="off")
        ctk.CTkSwitch(form, text="Share Anonymous Telemetry", variable=self.telemetry_var, onvalue="on", offvalue="off").grid(row=5, column=0, sticky="w", padx=20, pady=(0, 30))

    def change_theme(self, choice):
        ctk.set_appearance_mode(choice)
