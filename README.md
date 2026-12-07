# Linux System Information Dashboard
A simple web dashboard made with Python 3. It shows important information about an Ubuntu computer. It only reads system information and does not change any settings or files.
## Implemented Features
- **System & OS:** Shows the computer name, Ubuntu version, Linux kernel version, and system architecture.
- **Session & Uptime:** Shows the current username and how long the system has been running.
- **CPU, Memory & Disk:** Shows the number of CPU cores, system load, RAM usage, and disk space.
- **Sections & Refresh:** Organizes information into five sections. The **Refresh** button updates the information.
- **Read-Only Mode:** Only reads system information. It does not need extra libraries or `sudo`.
## Run on Ubuntu
```bash
git clone https://github.com/Amaraa0505/LinuxSystemInfoDashboard.git
cd LinuxSystemInfoDashboard
python3 sys_dashboard.py
```
