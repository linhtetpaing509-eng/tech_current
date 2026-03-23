import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import customtkinter as ctk
import subprocess
import sys
import os
import threading
import time
from datetime import datetime
from pathlib import Path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AdminToolModern:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("SAFE ADMIN TOOLS - Modern Edition")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        self.current_process = None
        self.stop_requested = False
        self.log_file = Path.home() / f"admin_tools_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.status_var = tk.StringVar(value="Ready")
        self.setup_ui()
        self.log("SAFE ADMIN TOOLS Started - Running as Administrator", tag="info")

    def log(self, message, tag=None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.output_text.configure(state="normal")
        if tag:
            self.output_text.insert(tk.END, log_entry, tag)
        else:
            self.output_text.insert(tk.END, log_entry)
        self.output_text.see(tk.END)
        self.status_var.set(message if tag != "error" else f"Error: {message}")
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)

    def run_command(self, cmd, title="Running Command"):
        def execute():
            self.output_text.configure(state="normal")
            self.output_text.delete(1.0, tk.END)
            self.log(f"Starting: {title}", tag="info")
            self.status_var.set("Processing...")
            self.stop_requested = False
            try:
                self.current_process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
                stdout_buffer = ''
                stderr_buffer = ''
                got_output = False
                while True:
                    if self.stop_requested:
                        self.log("Process stopped by user.", tag="error")
                        self.current_process.terminate()
                        break
                    out_char = self.current_process.stdout.read(1)
                    err_char = self.current_process.stderr.read(1)
                    if out_char:
                        got_output = True
                        stdout_buffer += out_char
                        if out_char == '\n':
                            self.log(stdout_buffer.rstrip(), tag="stdout")
                            stdout_buffer = ''
                        elif len(stdout_buffer) > 120:
                            self.log(stdout_buffer.rstrip(), tag="stdout")
                            stdout_buffer = ''
                    if err_char:
                        got_output = True
                        stderr_buffer += err_char
                        if err_char == '\n':
                            self.log(stderr_buffer.rstrip(), tag="error")
                            stderr_buffer = ''
                        elif len(stderr_buffer) > 120:
                            self.log(stderr_buffer.rstrip(), tag="error")
                            stderr_buffer = ''
                    if (not out_char and not err_char) and self.current_process.poll() is not None:
                        break
                # Flush any remaining buffer
                if stdout_buffer:
                    self.log(stdout_buffer.rstrip(), tag="stdout")
                if stderr_buffer:
                    self.log(stderr_buffer.rstrip(), tag="error")
                self.current_process.wait()
                if not self.stop_requested:
                    self.log("Command completed.", tag="info")
                    self.status_var.set("Completed")
            except Exception as e:
                self.log(f"ERROR: {str(e)}", tag="error")
                self.status_var.set("Error")
            finally:
                self.current_process = None
                self.stop_requested = False
            self.output_text.configure(state="normal")
        threading.Thread(target=execute, daemon=True).start()

    def stop_process(self):
        if self.current_process and self.current_process.poll() is None:
            self.stop_requested = True
            try:
                self.current_process.terminate()
                self.log("Process termination requested.", tag="error")
            except Exception as e:
                self.log(f"Failed to terminate process: {e}", tag="error")
        else:
            self.log("No running process to stop.", tag="info")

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

    def setup_ui(self):
        # Header
        header = ctk.CTkFrame(self.root, fg_color="#1a1a2e", corner_radius=12, height=60)
        header.pack(fill="x", padx=0, pady=(0, 0))
        ctk.CTkLabel(header, text="🛡️", font=ctk.CTkFont(size=32)).pack(side="left", padx=(18, 8), pady=8)
        ctk.CTkLabel(header, text="SAFE ADMIN TOOLS", font=ctk.CTkFont(size=26, weight="bold"), text_color="#00bfff").pack(side="left", padx=(0, 10), pady=8)
        ctk.CTkLabel(header, text="Modern Edition", font=ctk.CTkFont(size=14), text_color="#aaa").pack(side="left", padx=(0, 10), pady=8)

        # Main container
        main_frame = ctk.CTkFrame(self.root, fg_color="#23243a", corner_radius=16)
        main_frame.pack(fill="both", expand=True, padx=16, pady=(8, 0))

        # Tabs
        self.notebook = ctk.CTkTabview(main_frame)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.system_tab = self.notebook.add("System Info")
        self.maintenance_tab = self.notebook.add("Maintenance")
        self.network_tab = self.notebook.add("Network")
        self.security_tab = self.notebook.add("Security")
        self.tools_tab = self.notebook.add("Tools")
        self.setup_system_tab()
        self.setup_maintenance_tab()
        self.setup_network_tab()
        self.setup_security_tab()
        self.setup_tools_tab()

        # Output frame
        output_frame = ctk.CTkFrame(main_frame, fg_color="#181828", corner_radius=12)
        output_frame.pack(fill="x", padx=8, pady=(10, 0))
        output_top_row = ctk.CTkFrame(output_frame, fg_color="#181828")
        output_top_row.pack(fill="x", padx=0, pady=(10, 2))
        ctk.CTkLabel(output_top_row, text="Output Log:", font=ctk.CTkFont(weight="bold", size=15)).pack(side="left", padx=(10, 5))
        ctk.CTkButton(output_top_row, text="Clear Log", command=self.clear_log, width=80, height=28, corner_radius=8, fg_color="#222").pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Save Log", command=self.save_log, width=80, height=28, corner_radius=8, fg_color="#222").pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Copy All", command=self.copy_all, width=80, height=28, corner_radius=8, fg_color="#222").pack(side="right", padx=2)
        ctk.CTkButton(output_top_row, text="Stop Process", command=self.stop_process, width=110, height=28, corner_radius=8, fg_color="#ff5555").pack(side="right", padx=2)
        output_border = ctk.CTkFrame(output_frame, fg_color="#23243a", corner_radius=10)
        output_border.pack(fill="x", padx=8, pady=(0, 8))
        self.output_text = scrolledtext.ScrolledText(output_border, height=15, state="normal", bg="#181818", fg="white", font=("Consolas", 12), borderwidth=0, highlightthickness=0)
        self.output_text.pack(fill="x", padx=6, pady=6)
        self.output_text.tag_configure("stdout", foreground="#00ff00")
        self.output_text.tag_configure("error", foreground="#ff5555")
        self.output_text.tag_configure("info", foreground="#00bfff")

        # Status bar
        status_bar = ctk.CTkFrame(self.root, fg_color="#1a1a2e", height=28)
        status_bar.pack(side="bottom", fill="x")
        ctk.CTkLabel(status_bar, textvariable=self.status_var, font=ctk.CTkFont(size=13), text_color="#00bfff").pack(side="left", padx=12)

    def setup_system_tab(self):
        tab = self.system_tab
        for i in range(4):
            tab.grid_columnconfigure(i, weight=1, uniform="system")
        for i in range(6):
            tab.grid_rowconfigure(i, weight=1)
        buttons = [
            ("BIOS Serial", lambda: self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_BIOS | Select-Object -Property SerialNumber"', "BIOS Serial")),
            ("Battery Report", lambda: self.run_command('powercfg /batteryreport /output "%USERPROFILE%\\battery-report.html"', "Battery Report")),
            ("Battery Status", lambda: self.run_command('powershell -NoProfile -Command "Get-CimInstance -Namespace root/wmi -ClassName BatteryStatus -ErrorAction SilentlyContinue | Format-List -Property *"', "Battery Status")),
            ("System Info", lambda: self.run_command('systeminfo', "System Info")),
            ("Disk Space", lambda: self.run_command('powershell -NoProfile -Command "Get-PSDrive -PSProvider \"FileSystem\" | Select-Object Name, @{Name=\"UsedGB\";Expression={[math]::Round($_.Used/1GB,2)}}, @{Name=\"FreeGB\";Expression={[math]::Round($_.Free/1GB,2)}} | Format-Table -AutoSize"', "Disk Space")),
            ("Uptime", lambda: self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_OperatingSystem | Select-Object @{Name=\"Uptime\";Expression={(Get-Date) - $_.LastBootUpTime}}"', "System Uptime")),
            ("Programs", lambda: self.run_command('powershell -NoProfile -Command "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName, DisplayVersion, Publisher | Format-Table -AutoSize"', "Installed Programs")),
            ("Startup", lambda: self.run_command('powershell -NoProfile -Command "Get-CimInstance Win32_StartupCommand | Select-Object Name, Command, Location | Format-Table -AutoSize"', "Startup Programs")),
            ("Windows Info", lambda: self.run_command(
                'powershell -NoProfile -Command "'
                + '$os = Get-CimInstance Win32_OperatingSystem; '
                + 'Write-Output \"Product Name: $($os.Caption)\"; '
                + 'Write-Output \"Version: $($os.Version)\"; '
                + 'Write-Output \"Build Number: $($os.BuildNumber)\"; '
                + 'Write-Output \"Registered User: $($os.RegisteredUser)\"; '
                + 'Write-Output \"Serial Number: $($os.SerialNumber)\"; '
                + 'if ($os.InstallDate) { '
                + '  try { $instDate = [Management.ManagementDateTimeConverter]::ToDateTime($os.InstallDate); Write-Output \"Install Date: $instDate\" } catch { Write-Output \"Install Date: (unavailable)\" } '
                + '} else { Write-Output \"Install Date: (unavailable)\" } '
                + 'if ($os.LastBootUpTime) { '
                + '  try { $bootDate = [Management.ManagementDateTimeConverter]::ToDateTime($os.LastBootUpTime); Write-Output \"Last Boot Time: $bootDate\" } catch { Write-Output \"Last Boot Time: (unavailable)\" } '
                + '} else { Write-Output \"Last Boot Time: (unavailable)\" } '
                + 'Write-Output \"OS Architecture: $($os.OSArchitecture)\"; '
                + 'Write-Output \"Organization: $($os.Organization)\"; '
                + 'Write-Output \"Windows Directory: $($os.WindowsDirectory)\"; '
                + 'Write-Output \"System Directory: $($os.SystemDirectory)\"; '
                + 'Write-Output \"Build Type: $($os.BuildType)\"; '
                + 'Write-Output \"Other Info: $($os.OtherTypeDescription)\"; '
                + 'Write-Output \"\n--- winver ---\n\"; '
                + 'Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsHardwareAbstractionLayer, WindowsBuildLabEx, WindowsEditionId, WindowsInstallationType, WindowsInstallDateFromRegistry, WindowsProductId, WindowsRegisteredOrganization, WindowsRegisteredOwner, WindowsSystemRoot, WindowsReleaseId, WindowsDisplayVersion | Format-List | Out-String | Write-Output; '
                + '"',
                "Windows Info (All)"
            )),
            ("Users", lambda: self.run_command('net user', "Local Users")),
            ("Current User", lambda: self.run_command('powershell -NoProfile -Command "Write-Output \"Username: $env:USERNAME\"; Write-Output \"User Domain: $env:USERDOMAIN\"; whoami; whoami /groups; whoami /priv"', "Current User Info")),
            ("Processes", lambda: self.run_command('tasklist', "Running Processes")),
        ]
        row, col = 0, 0
        for text, command in buttons:
            btn = ctk.CTkButton(tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="ew")
            col += 1
            if col > 3:
                col = 0
                row += 1

    def setup_maintenance_tab(self):
        tab = self.maintenance_tab
        for i in range(4):
            tab.grid_columnconfigure(i, weight=1, uniform="maintenance")
        for i in range(4):
            tab.grid_rowconfigure(i, weight=1)
        buttons = [
            ("SFC /scannow", lambda: self.run_command('cmd /c "sfc /scannow"', "SFC Scan (Realtime)")),
            ("DISM Restore", lambda: self.run_command('dism /Online /Cleanup-Image /RestoreHealth', "DISM Restore")),
            ("Clear Temp", lambda: self.run_command(
                'powershell -NoProfile -Command "'
                + '$temp = $env:TEMP; '
                + 'Get-ChildItem -Path $temp -Recurse -Force | ForEach-Object { '
                + '    try { '
                + '        if ($_.PSIsContainer) { Remove-Item $_.FullName -Recurse -Force -ErrorAction Stop; Write-Output \"Deleted folder: $($_.FullName)\" } '
                + '        else { Remove-Item $_.FullName -Force -ErrorAction Stop; Write-Output \"Deleted file: $($_.FullName)\" } '
                + '    } catch {} '
                + '}"',
                "Clear Temp (Safe)"
            )),
            ("Restart Explorer", lambda: self.run_command('taskkill /f /im explorer.exe & start explorer.exe', "Restart Explorer")),
            ("Windows Update", lambda: subprocess.Popen('start ms-settings:windowsupdate', shell=True)),
            ("Event Logs", lambda: self.run_command('powershell -NoProfile -Command "Get-EventLog -LogName System -Newest 20 | Format-Table TimeGenerated, EntryType, Source, EventID, Message -AutoSize"', "Event Logs")),
            ("Kill Process", self.kill_process_ui),
            ("Task Scheduler", lambda: subprocess.Popen('start taskschd.msc', shell=True)),
            ("Services", lambda: subprocess.Popen('start services.msc', shell=True)),
            ("Group Policy", lambda: subprocess.Popen('start gpedit.msc', shell=True)),
            ("Registry", lambda: subprocess.Popen('start regedit', shell=True)),
            ("Device Manager", lambda: subprocess.Popen('start devmgmt.msc', shell=True)),
        ]
        row, col = 0, 0
        for text, command in buttons:
            btn = ctk.CTkButton(tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="ew")
            col += 1
            if col > 3:
                col = 0
                row += 1

    def setup_network_tab(self):
        tab = self.network_tab
        for i in range(2):
            tab.grid_columnconfigure(i, weight=1, uniform="network")
        for i in range(7):
            tab.grid_rowconfigure(i, weight=1)
        buttons = [
            ("IP Config", lambda: self.run_command('ipconfig /all', "IP Config")),
            ("Ping Google", lambda: self.run_command('ping www.google.com', "Ping Google")),
            ("Netstat", lambda: self.run_command('netstat -ano', "Netstat")),
            ("Flush DNS", lambda: self.run_command('ipconfig /flushdns', "Flush DNS")),
            ("WiFi Profiles", lambda: self.run_command('netsh wlan show profiles', "WiFi Profiles")),
        ]
        row = 0
        for text, command in buttons:
            btn = ctk.CTkButton(tab, text=text, command=command, height=28, width=1)
            btn.grid(row=row, column=0, columnspan=2, padx=2, pady=2, sticky="ew")
            row += 1

    def setup_security_tab(self):
        tab = self.security_tab
        for i in range(2):
            tab.grid_columnconfigure(i, weight=1, uniform="security")
        for i in range(3):
            tab.grid_rowconfigure(i, weight=1)
        buttons = [
            ("Defender Quick", lambda: self.run_command('powershell -NoProfile -Command "Start-MpScan -ScanType QuickScan"', "Defender Quick Scan")),
            ("Defender Full", lambda: self.run_command('powershell -NoProfile -Command "Start-MpScan -ScanType FullScan"', "Defender Full Scan")),
            ("Activation Status", lambda: self.run_command('cscript //nologo %windir%\\system32\\slmgr.vbs /xpr',"Activation Status")),
        ]
        row = 0
        for text, command in buttons:
            btn = ctk.CTkButton(tab, text=text, command=command, height=32, width=1, fg_color="red" if "Defender" in text else None)
            btn.grid(row=row, column=0, columnspan=2, padx=2, pady=2, sticky="ew")
            row += 1

    def setup_tools_tab(self):
        tab = self.tools_tab
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        frame = ctk.CTkFrame(tab)
        frame.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(frame, text="Kill Process:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.process_entry = ctk.CTkEntry(frame, placeholder_text="Enter process name (e.g. notepad.exe)")
        self.process_entry.pack(pady=(0, 10), fill="x")
        ctk.CTkButton(frame, text="Kill Process", command=self.kill_process, fg_color="red", height=28, width=1).pack(pady=2)

    def kill_process_ui(self):
        self.notebook.set("Tools")
        self.process_entry.focus()

    def kill_process(self):
        pname = self.process_entry.get().strip()
        if pname:
            self.run_command(f'taskkill /F /IM "{pname}"', f"Kill {pname}")
            self.process_entry.delete(0, tk.END)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = AdminToolModern()
    app.run()
