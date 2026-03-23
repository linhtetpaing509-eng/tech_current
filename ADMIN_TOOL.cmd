@echo off
setlocal EnableDelayedExpansion
title SAFE ADMIN TOOLS - Powered by Dell Concept Store
color 6

mode con: cols=80 lines=47

@echo off
:: Check for admin rights
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as admin...
) else (
    echo Relaunching as admin...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit
)


:: Auto-elevate to Admin
powershell -NoProfile -Command ^
  "if (-not (([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator))) { Start-Process -FilePath '%~f0' -ArgumentList '%*' -Verb RunAs; exit 1 } else { exit 0 }" >nul 2>&1
if %errorlevel% neq 0 exit /b

:: Optional logging
set LOGFILE=%USERPROFILE%\admin_tools_%COMPUTERNAME%_%DATE:~10,4%%DATE:~4,2%%DATE:~7,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%.log
echo Started admin_tools at %DATE% %TIME% > "%TEMP%\admin_tools_last_run.log" 2>nul

:pause_and_return
echo.
pause
goto :menu

:: === Functions 1–15 ===
:opt1_serial
echo.
echo === BIOS Serial Number ===
powershell -NoProfile -Command "Get-CimInstance Win32_BIOS | Select-Object -Property SerialNumber"
goto :pause_and_return

:opt2_battery_report
echo.
echo Generating battery report...
powercfg /batteryreport /output "%USERPROFILE%\battery-report.html" >nul 2>&1
if exist "%USERPROFILE%\battery-report.html" (
    echo Opening battery report...
    start "" "%USERPROFILE%\battery-report.html"
) else (
    echo Failed to create battery report.
)
goto :pause_and_return

:opt3_battery_status
echo.
echo === Current Battery Status ===
powershell -NoProfile -Command ^
  "Get-CimInstance -Namespace root\wmi -ClassName BatteryStatus -ErrorAction SilentlyContinue | Format-List -Property *; if (-not $?) { Get-WmiObject Win32_Battery | Format-List * }"
goto :pause_and_return

:opt4_defender_quick
echo.
echo === Windows Defender Quick Scan ===
powershell -NoProfile -Command "Start-MpScan -ScanType QuickScan"
echo Quick scan started.
goto :pause_and_return

:opt5_defender_full
echo.
echo === Windows Defender Full Scan ===
powershell -NoProfile -Command "Start-MpScan -ScanType FullScan"
echo Full scan started.
goto :pause_and_return

:opt6_sfc
echo.
echo Running SFC /scannow...
sfc /scannow
goto :pause_and_return

:opt7_dism
echo.
echo Running DISM RestoreHealth...
dism /Online /Cleanup-Image /RestoreHealth
goto :pause_and_return

:opt8_sysinfo
echo.
echo Generating system info...
systeminfo > "%USERPROFILE%\systeminfo.txt"
start notepad "%USERPROFILE%\systeminfo.txt"
goto :pause_and_return

:opt9_devmgmt
echo.
echo Opening Device Manager...
start devmgmt.msc
goto :pause_and_return

:opt10_activate
echo.
echo Running Activation Script...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://get.activated.win | iex"
goto :pause_and_return

:opt11_ipconfig
echo.
echo === IP Configuration ===
ipconfig /all
goto :pause_and_return

:opt12_ping
echo.
echo === Testing Internet Connectivity ===
ping www.google.com
goto :pause_and_return

:opt13_netstat
echo.
echo === Active Network Connections ===
netstat -ano
goto :pause_and_return

:opt14_flushdns
echo.
echo === Flushing DNS Cache ===
ipconfig /flushdns
goto :pause_and_return

:opt15_wifi_profiles
echo.
echo === Saved Wi-Fi Profiles ===
netsh wlan show profiles
goto :pause_and_return

:: === New Functions 16–32 ===
:opt16_installed_programs
echo.
echo === Installed Programs ===
powershell -NoProfile -Command "Get-ItemProperty HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\* | Select-Object DisplayName, DisplayVersion, Publisher | Format-Table -AutoSize"
goto :pause_and_return

:opt17_startup_programs
echo.
echo === Startup Programs ===
powershell -NoProfile -Command "Get-CimInstance Win32_StartupCommand | Select-Object Name, Command, Location | Format-Table -AutoSize"
goto :pause_and_return

:opt18_disk_space
echo.
echo === Disk Space Usage ===
powershell -NoProfile -Command "Get-PSDrive -PSProvider 'FileSystem' | Select-Object Name, @{Name='UsedGB';Expression={[math]::Round($_.Used/1GB,2)}}, @{Name='FreeGB';Expression={[math]::Round($_.Free/1GB,2)}} | Format-Table -AutoSize"
goto :pause_and_return

:opt19_event_logs
echo.
echo === Recent System Event Logs ===
powershell -NoProfile -Command "Get-EventLog -LogName System -Newest 20 | Format-Table TimeGenerated, EntryType, Source, EventID, Message -AutoSize"
goto :pause_and_return

:opt20_restart_explorer
echo.
echo Restarting Windows Explorer...
taskkill /f /im explorer.exe
start explorer.exe
goto :pause_and_return

:opt21_clear_temp
echo.
echo Clearing Temp Files...
del /q /f "%TEMP%\*.*" >nul 2>&1
echo Temp files cleared.
goto :pause_and_return

:opt22_windows_update
echo.
echo Opening Windows Update Settings...
start ms-settings:windowsupdate
goto :pause_and_return

:opt23_processes
echo.
echo === Running Processes ===
tasklist
goto :pause_and_return

:opt24_kill_process
echo.
set /p pname="Enter process name to kill (e.g. notepad.exe): "
taskkill /f /im %pname%
goto :pause_and_return

:opt25_uptime
echo.
echo === System Uptime ===
powershell -NoProfile -Command "Get-CimInstance Win32_OperatingSystem | Select-Object @{Name='Uptime';Expression={(Get-Date) - $_.LastBootUpTime}}"
goto :pause_and_return

:opt26_users
echo.
echo === Local User Accounts ===
net user
goto :pause_and_return

:opt27_current_user
echo.
echo === Current User Info ===
whoami /all
goto :pause_and_return

:opt28_windows_version
echo.
echo === Windows Version ===
ver
systeminfo | findstr /B /C:"OS Name" /C:"OS Version"

echo.
echo === Windows License Key ===
powershell -command "Get-CimInstance -Query 'select * from SoftwareLicensingService' | Select-Object -ExpandProperty OA3xOriginalProductKey"

echo.
echo === Windows License Details (slmgr /dli) ===
slmgr /dli

echo.
echo === Windows License Detailed Info (slmgr /xpr) ===
slmgr /xpr

goto :pause_and_return



:opt29_task_scheduler
echo.
echo Opening Task Scheduler...
start taskschd.msc
goto :pause_and_return

:opt30_services
echo.
echo Opening Services Manager...
start services.msc
goto :pause_and_return

:opt31_group_policy
echo.
echo Opening Group Policy Editor...
start gpedit.msc
goto :pause_and_return

:opt32_registry
echo.
echo Opening Registry Editor...
start regedit
goto :pause_and_return

:: === Menu ===
:menu
cls
echo================================================================================
echo                        SAFE ADMIN TOOLS - ADMIN MENU
echo================================================================================
echo                         Created By: Harry (coder O2)
echo                        Powered By: Dell Concept Store
echo================================================================================
echo  [ 1] Show BIOS Serial Number          [17] List Startup Programs          
echo.
echo  [ 2] Generate Battery Report          [18] Check Disk Space Usage
echo.
echo  [ 3] Show Battery Status              [19] View Windows Event Logs
echo.
echo  [ 4] Defender Quick Scan              [20] Restart Windows Explorer
echo.
echo  [ 5] Defender Full Scan               [21] Clear Temp Files
echo.
echo  [ 6] Run SFC /scannow                 [22] Open Windows Update Settings
echo.
echo  [ 7] Run DISM RestoreHealth           [23] View Running Processes
echo.
echo  [ 8] Generate System Info             [24] Kill a Process by Name
echo.
echo  [ 9] Open Device Manager              [25] Show System Uptime
echo.
echo  [10] Run Activation Script            [26] List Local User Accounts
echo.
echo  [11] Show IP Configuration            [27] Show Current User Info
echo.
echo  [12] Test Internet (Ping Google)      [28] Check Windows Version
echo.
echo  [13] Show Active Network Connections  [29] Open Task Scheduler
echo.
echo  [14] Flush DNS Cache                  [30] Open Services Manager
echo.
echo  [15] Show Wi-Fi Profiles              [31] Open Group Policy Editor
echo.
echo  [16] View Installed Programs          [32] Open Registry Editor
echo.
echo  [ 0] Exit
echo================================================================================
echo.
set /p choice="Select an option (or run script with number argument): "
echo.
echo.
::



if "%choice%"=="0" exit /b
if "%choice%"=="1" goto opt1_serial
if "%choice%"=="2" goto opt2_battery_report
if "%choice%"=="3" goto opt3_battery_status
if "%choice%"=="4" goto opt4_defender_quick
if "%choice%"=="5" goto opt5_defender_full
if "%choice%"=="6" goto opt6_sfc
if "%choice%"=="7" goto opt7_dism
if "%choice%"=="8" goto opt8_sysinfo
if "%choice%"=="9" goto opt9_devmgmt
if "%choice%"=="10" goto opt10_activate
if "%choice%"=="11" goto opt11_ipconfig
if "%choice%"=="12" goto opt12_ping
if "%choice%"=="13" goto opt13_netstat
if "%choice%"=="14" goto opt14_flushdns
if "%choice%"=="15" goto opt15_wifi_profiles
if "%choice%"=="16" goto opt16_installed_programs
if "%choice%"=="17" goto opt17_startup_programs
if "%choice%"=="18" goto opt18_disk_space
if "%choice%"=="19" goto opt19_event_logs
if "%choice%"=="20" goto opt20_restart_explorer
if "%choice%"=="21" goto opt21_clear_temp
if "%choice%"=="22" goto opt22_windows_update
if "%choice%"=="23" goto opt23_processes
if "%choice%"=="24" goto opt24_kill_process
if "%choice%"=="25" goto opt25_uptime
if "%choice%"=="26" goto opt26_users
if "%choice%"=="27" goto opt27_current_user
if "%choice%"=="28" goto opt28_windows_version
if "%choice%"=="29" goto opt29_task_scheduler
if "%choice%"=="30" goto opt30_services
if "%choice%"=="31" goto opt31_group_policy
if "%choice%"=="32" goto opt32_registry

if "%arg%"=="0" exit /b
if "%arg%"=="1" goto opt1_serial
if "%arg%"=="2" goto opt2_battery_report
if "%arg%"=="3" goto opt3_battery_status
if "%arg%"=="4" goto opt4_defender_quick
if "%arg%"=="5" goto opt5_defender_full
if "%arg%"=="6" goto opt6_sfc
if "%arg%"=="7" goto opt7_dism
if "%arg%"=="8" goto opt8_sysinfo
if "%arg%"=="9" goto opt9_devmgmt
if "%arg%"=="10" goto opt10_activate
if "%arg%"=="11" goto opt11_ipconfig
if "%arg%"=="12" goto opt12_ping
if "%arg%"=="13" goto opt13_netstat
if "%arg%"=="14" goto opt14_flushdns
if "%arg%"=="15" goto opt15_wifi_profiles
if "%arg%"=="16" goto opt16_installed_programs
if "%arg%"=="17" goto opt17_startup_programs
if "%arg%"=="18" goto opt18_disk_space
if "%arg%"=="19" goto opt19_event_logs
if "%arg%"=="20" goto opt20_restart_explorer
if "%arg%"=="21" goto opt21_clear_temp
if "%arg%"=="22" goto opt22_windows_update	
if "%arg%"=="23" goto opt23_processes
if "%arg%"=="24" goto opt24_kill_process
if "%arg%"=="25" goto opt25_uptime
if "%arg%"=="26" goto opt26_users
if "%arg%"=="27" goto opt27_current_user
if "%arg%"=="28" goto opt28_windows_version
if "%arg%"=="29" goto opt29_task_scheduler
if "%arg%"=="30" goto opt30_services
if "%arg%"=="31" goto opt31_group_policy
if "%arg%"=="32" goto opt32_registry