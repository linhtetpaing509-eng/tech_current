import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import customtkinter as ctk
import subprocess
import sys
import os
import threading
import time
from datetime import datetime
import psutil
import requests
from pathlib import Path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AdminToolsGUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("SAFE ADMIN TOOLS - Powered by Dell Concept Store")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # Check admin rights
        if not self.is_admin():
            messagebox.showwarning("Admin Required", "Please run as Administrator!")
            self.root.destroy()
            sys.exit()
        
        self.setup_ui()
        self.log_file = Path.home() / f"admin_tools_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
    def is_admin(self):
        try:
            return os.getuid() == 0
        except AttributeError:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        
    def log(self, message, tag=None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.output_text.configure(state="normal")
        if tag:
            self.output_text.insert(tk.END, log_entry, tag)
        else:
            self.output_text.insert(tk.END, log_entry)
        self.output_text.see(tk.END)
        self.root.update()
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    
    def run_command(self, cmd, title="Running Command"):
        def execute():
            self.output_text.configure(state="normal")
            self.log(f"Starting: {title}", tag="info")
            self.stop_requested = False
            try:
                self.current_process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
                while True:
                    if self.stop_requested:
                        self.log("Process stopped by user.", tag="error")
                        self.current_process.terminate()
                        break
                    output = self.current_process.stdout.readline()
                    if output:
                        self.log(output.rstrip(), tag="stdout")
                    err = self.current_process.stderr.readline()
                    if err:
                        self.log(err.rstrip(), tag="error")
                    if output == '' and err == '' and self.current_process.poll() is not None:
                        break
                self.current_process.wait()
                if not self.stop_requested:
                    self.log("Command completed.", tag="info")
            except Exception as e:
                self.log(f"ERROR: {str(e)}", tag="error")
            finally:
                self.current_process = None
                self.stop_requested = False
            self.output_text.configure(state="normal")
        threading.Thread(target=execute, daemon=True).start()

    def stop_process(self):
        if hasattr(self, 'current_process') and self.current_process and self.current_process.poll() is None:
            self.stop_requested = True
            try:
                self.current_process.terminate()
                self.log("Process termination requested.", tag="error")
            except Exception as e:
                self.log(f"Failed to terminate process: {e}", tag="error")
        else:
            self.log("No running process to stop.", tag="info")
    
    def setup_ui(self):
        # Main container
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # (Removed bottom_frame, buttons will be in output_frame row)
        
        # Title
        title_label = ctk.CTkLabel(main_frame, text="SAFE ADMIN TOOLS", 
                                  font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(pady=(20, 10))
        
        subtitle_label = ctk.CTkLabel(main_frame, text="Powered by Dell Concept Store | Created by Harry (coder O2)",
                                     font=ctk.CTkFont(size=14))
        subtitle_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ctk.CTkTabview(main_frame)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # System Tab
        self.system_tab = self.notebook.add("System Info")
        self.setup_system_tab()
        
        # Maintenance Tab
        self.maintenance_tab = self.notebook.add("Maintenance")
        self.setup_maintenance_tab()
        
        # Network Tab
        self.network_tab = self.notebook.add("Network")
        self.setup_network_tab()
        
        # Security Tab
        self.security_tab = self.notebook.add("Security")
        self.setup_security_tab()
        
        # Tools Tab
        self.tools_tab = self.notebook.add("Tools")
        self.setup_tools_tab()
        
        # Output frame
        output_frame = ctk.CTkFrame(main_frame)
        output_frame.pack(fill="x", padx=10, pady=(10, 0))
        # Row for Output Log label and control buttons
        output_top_row = ctk.CTkFrame(output_frame)
        output_top_row.pack(fill="x", padx=0, pady=(10, 2))
        ctk.CTkLabel(output_top_row, text="Output Log:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 5))
        ctk.CTkButton(output_top_row, text="Clear Log", command=self.clear_log, width=80, height=28).pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Save Log", command=self.save_log, width=80, height=28).pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Copy All", command=self.copy_all, width=80, height=28).pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Stop Process", command=self.stop_process, width=110, height=28, fg_color="#ff5555").pack(side="right", padx=2)
        self.output_text = scrolledtext.ScrolledText(output_frame, height=15, state="normal", bg="#181818", fg="white", font=("Consolas", 11))
        self.output_text.pack(fill="x", padx=10, pady=(0, 2))

        # Spacer to push buttons further down
        ctk.CTkLabel(self.root, text="").pack(side="bottom", fill="x", padx=10, pady=(0, 2))
        # Tag config for colors
        self.output_text.tag_configure("stdout", foreground="#00ff00")
        self.output_text.tag_configure("error", foreground="#ff5555")
        self.output_text.tag_configure("info", foreground="#00bfff")

        # (Removed: all control buttons are now in output_top_row)
    
    def setup_system_tab(self):
        # Grid layout for buttons
        for i in range(4):
            self.system_tab.grid_columnconfigure(i, weight=1, uniform="system")
        for i in range(6):
            self.system_tab.grid_rowconfigure(i, weight=1)
        
        buttons = [
            ("BIOS Serial", self.bios_serial),
            ("Battery Report", self.battery_report),
            ("Battery Status", self.battery_status),
            ("System Info", self.system_info),
            ("Disk Space", self.disk_space),
            ("Uptime", self.system_uptime),
            ("Programs", self.installed_programs),
            ("Startup", self.startup_programs),
            ("Windows Info", self.windows_info),
            ("Users", self.local_users),
            ("Current User", self.current_user),
            ("Processes", self.running_processes)
        ]
        
        row, col = 0, 0
        for text, command in buttons:
            btn = ctk.CTkButton(self.system_tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="ew")
            col += 1
            if col > 3:
                col = 0
                row += 1
    
    def setup_maintenance_tab(self):
        for i in range(4):
            self.maintenance_tab.grid_columnconfigure(i, weight=1, uniform="maintenance")
        for i in range(4):
            self.maintenance_tab.grid_rowconfigure(i, weight=1)
        
        buttons = [
            ("SFC /scannow", self.sfc_scan),
            ("DISM Restore", self.dism_restore),
            ("Clear Temp", self.clear_temp),
            ("Restart Explorer", self.restart_explorer),
            ("Windows Update", self.windows_update),
            ("Event Logs", self.event_logs),
            ("Kill Process", self.kill_process_ui),
            ("Task Scheduler", self.task_scheduler),
            ("Services", self.services_manager),
            ("Group Policy", self.group_policy),
            ("Registry", self.registry_editor),
            ("Device Manager", self.device_manager)
        ]
        
        row, col = 0, 0
        for text, command in buttons:
            btn = ctk.CTkButton(self.maintenance_tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="ew")
            col += 1
            if col > 3:
                col = 0
                row += 1
    
    def setup_network_tab(self):
        for i in range(2):
            self.network_tab.grid_columnconfigure(i, weight=1, uniform="network")
        for i in range(7):
            self.network_tab.grid_rowconfigure(i, weight=1)
        
        buttons = [
            ("IP Config", self.ipconfig),
            ("Ping Google", self.ping_google),
            ("Netstat", self.netstat),
            ("Flush DNS", self.flush_dns),
            ("WiFi Profiles", self.wifi_profiles)
        ]
        
        row = 0
        for text, command in buttons:
            btn = ctk.CTkButton(self.network_tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=0, columnspan=2, padx=2, pady=2, sticky="ew")
            row += 1
    
    def setup_security_tab(self):
        for i in range(2):
            self.security_tab.grid_columnconfigure(i, weight=1, uniform="security")
        for i in range(3):
            self.security_tab.grid_rowconfigure(i, weight=1)
        
        buttons = [
            ("Defender Quick", self.defender_quick),
            ("Defender Full", self.defender_full),
            ("Activation*", lambda: self.run_command('powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://get.activated.win | iex"', "Activation Script"))
        ]
        
        row = 0
        for text, command in buttons:
            btn = ctk.CTkButton(self.security_tab, text=text, command=command, height=32, width=1, fg_color="red" if "Defender" in text else None)
            btn.grid(row=row, column=0, columnspan=2, padx=2, pady=2, sticky="ew")
            row += 1
    
    def setup_tools_tab(self):
        self.tools_tab.grid_columnconfigure(0, weight=1)
        self.tools_tab.grid_rowconfigure(0, weight=1)
        
        # Process killer with entry
        frame = ctk.CTkFrame(self.tools_tab)
        frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(frame, text="Kill Process:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.process_entry = ctk.CTkEntry(frame, placeholder_text="Enter process name (e.g. notepad.exe)")
        self.process_entry.pack(pady=(0, 10), fill="x")
        
        ctk.CTkButton(frame, text="Kill Process", command=self.kill_process, fg_color="red", height=28, width=1).pack(pady=2)
    
    # System Functions
    def bios_serial(self): self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_BIOS | Select-Object -Property SerialNumber"', "BIOS Serial")
    def battery_report(self): self.run_command('powercfg /batteryreport /output "%USERPROFILE%\\battery-report.html"', "Battery Report")
    def battery_status(self): self.run_command('powershell -NoProfile -Command "Get-CimInstance -Namespace root/wmi -ClassName BatteryStatus -ErrorAction SilentlyContinue | Format-List -Property *"', "Battery Status")
    def system_info(self):
        self.run_command('systeminfo', "System Info")
    def disk_space(self): self.run_command('powershell -NoProfile -Command "Get-PSDrive -PSProvider \'FileSystem\' | Select-Object Name, @{Name=\'UsedGB\';Expression={[math]::Round($_.Used/1GB,2)}}, @{Name=\'FreeGB\';Expression={[math]::Round($_.Free/1GB,2)}} | Format-Table -AutoSize"', "Disk Space")
    def system_uptime(self): self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_OperatingSystem | Select-Object @{Name=\'Uptime\';Expression={(Get-Date) - $_.LastBootUpTime}}"', "System Uptime")
    def installed_programs(self): self.run_command('powershell -NoProfile -Command "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName, DisplayVersion, Publisher | Format-Table -AutoSize"', "Installed Programs")
    def startup_programs(self): self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_StartupCommand | Select-Object Name, Command, Location | Format-Table -AutoSize"', "Startup Programs")
    def windows_info(self): self.run_command('ver & systeminfo | findstr /B /C:"OS Name" /C:"OS Version" & slmgr /dli & slmgr /xpr', "Windows Info")
    def local_users(self): self.run_command('net user', "Local Users")
    def current_user(self): self.run_command('whoami /all', "Current User")
    def running_processes(self): self.run_command('tasklist', "Running Processes")
    
    # Maintenance Functions
    def sfc_scan(self): self.run_command('cmd /c "sfc /scannow"', "SFC Scan (Realtime)")
    def dism_restore(self): self.run_command('dism /Online /Cleanup-Image /RestoreHealth', "DISM Restore")
    def clear_temp(self): self.run_command('del /q /f "%TEMP%\\*.*"', "Clear Temp")
    def restart_explorer(self): self.run_command('taskkill /f /im explorer.exe & start explorer.exe', "Restart Explorer")
    def windows_update(self): subprocess.Popen('start ms-settings:windowsupdate', shell=True)
    def event_logs(self): self.run_command('powershell -NoProfile -Command "Get-EventLog -LogName System -Newest 20 | Format-Table TimeGenerated, EntryType, Source, EventID, Message -AutoSize"', "Event Logs")
    def task_scheduler(self): subprocess.Popen('start taskschd.msc', shell=True)
    def services_manager(self): subprocess.Popen('start services.msc', shell=True)
    def group_policy(self): subprocess.Popen('start gpedit.msc', shell=True)
    def registry_editor(self): subprocess.Popen('start regedit', shell=True)
    def device_manager(self): subprocess.Popen('start devmgmt.msc', shell=True)
    
    # Network Functions
    def ipconfig(self): self.run_command('ipconfig /all', "IP Config")
    def ping_google(self): self.run_command('ping www.google.com', "Ping Google")
    def netstat(self): self.run_command('netstat -ano', "Netstat")
    def flush_dns(self): self.run_command('ipconfig /flushdns', "Flush DNS")
    def wifi_profiles(self): self.run_command('netsh wlan show profiles', "WiFi Profiles")
    
    # Security Functions
    def defender_quick(self): self.run_command('powershell -NoProfile -Command "Start-MpScan -ScanType QuickScan"', "Defender Quick Scan")
    def defender_full(self): self.run_command('powershell -NoProfile -Command "Start-MpScan -ScanType FullScan"', "Defender Full Scan")
    
    # Process killer
    def kill_process_ui(self):
        self.notebook.set("Tools")
        self.process_entry.focus()
    
    def kill_process(self):
        pname = self.process_entry.get().strip()
        if pname:
            self.run_command(f'taskkill /f /im {pname}', f"Kill {pname}")
            self.process_entry.delete(0, tk.END)
    
    # Utility functions
    def clear_log(self):
        self.output_text.delete(1.0, tk.END)
    
    def save_log(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.output_text.get(1.0, tk.END))
            messagebox.showinfo("Success", "Log saved successfully!")
    
    def copy_all(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.output_text.get(1.0, tk.END))
        messagebox.showinfo("Copied", "All output copied to clipboard!")
    
    def run(self):
        self.log("SAFE ADMIN TOOLS Started - Running as Administrator")
        self.root.mainloop()

if __name__ == "__main__":
    import ctypes
    app = AdminToolsGUI()
    app.run()