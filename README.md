# Linux System Information Dashboard

A lightweight, read-only web dashboard built with Python 3 to display essential Ubuntu system and hardware metrics in one place without modifying any system or user configurations.

## Implemented Features
- **System & OS:** Displays hostname, Ubuntu distribution version, Linux kernel release, and system architecture.
- **Session & Uptime:** Shows the currently logged-in username and total system uptime (days, hours, minutes).
- **CPU, Memory & Disk:** Displays logical CPU core count, system load averages (1m, 5m, 15m), total/used/available RAM, and root (`/`) disk capacity with percentage usage bars.
- **Organized Sections & Refresh:** Groups information into five clearly labeled sections with a **Refresh** button to re-query live system metrics on demand.
- **Read-Only Mode:** Performs read operations only (`0` external dependencies, no `sudo` required).

## How to Run (Ubuntu)
```bash
git clone [https://github.com/Amaraa0505/LinuxSystemInfoDashboard.git](https://github.com/Amaraa0505/LinuxSystemInfoDashboard.git)
cd LinuxSystemInfoDashboard
python3 sys_dashboard.py