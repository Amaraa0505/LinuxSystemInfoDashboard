#!/usr/bin/env python3
from datetime import datetime
import getpass
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import platform
import shutil
import socket
import subprocess

HOST = "0.0.0.0"
PORT = 8080


def get_os_info():
  try:
    with open("/etc/os-release", "r") as f:
      for line in f:
        if line.startswith("PRETTY_NAME="):
          return line.split("=", 1)[1].strip().strip('"')
  except FileNotFoundError:
    pass
  return f"{platform.system()} {platform.release()}"


def get_uptime():
  try:
    with open("/proc/uptime", "r") as f:
      uptime_seconds = float(f.readline().split()[0])
    days = int(uptime_seconds // 86400)
    hours = int((uptime_seconds % 86400) // 3600)
    minutes = int((uptime_seconds % 3600) // 60)
    return f"{days}d {hours}h {minutes}m"
  except Exception:
    return "Unavailable"


def get_cpu_info():
  model = "Unknown CPU"
  try:
    with open("/proc/cpuinfo", "r") as f:
      for line in f:
        if "model name" in line:
          model = line.split(":", 1)[1].strip()
          break
  except Exception:
    pass

  cores = os.cpu_count() or "N/A"
  load1, load5, load15 = os.getloadavg()
  return {
      "model": model,
      "cores": cores,
      "load": f"{load1:.2f}, {load5:.2f}, {load15:.2f} (1m, 5m, 15m)",
  }


def get_memory_info():
  mem = {}
  try:
    with open("/proc/meminfo", "r") as f:
      for line in f:
        parts = line.split()
        if parts[0] in ("MemTotal:", "MemAvailable:"):
          mem[parts[0].rstrip(":")] = int(parts[1])  # in kB
    total_gb = mem["MemTotal"] / (1024**2)
    avail_gb = mem["MemAvailable"] / (1024**2)
    used_gb = total_gb - avail_gb
    percent = (used_gb / total_gb) * 100
    return {
        "total": f"{total_gb:.2f} GB",
        "used": f"{used_gb:.2f} GB ({percent:.1f}%)",
        "available": f"{avail_gb:.2f} GB",
        "percent": round(percent, 1),
    }
  except Exception:
    return {"total": "N/A", "used": "N/A", "available": "N/A", "percent": 0}


def get_disk_info():
  total, used, free = shutil.disk_usage("/")
  gb = 1024**3
  percent = (used / total) * 100
  return {
      "total": f"{total / gb:.2f} GB",
      "used": f"{used / gb:.2f} GB ({percent:.1f}%)",
      "free": f"{free / gb:.2f} GB",
      "percent": round(percent, 1),
  }


def render_html():
  hostname = socket.gethostname()
  os_name = get_os_info()
  kernel = platform.release()
  arch = platform.machine()
  user = getpass.getuser()
  uptime = get_uptime()
  cpu = get_cpu_info()
  mem = get_memory_info()
  disk = get_disk_info()
  timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ubuntu System Dashboard - {hostname}</title>
    <style>
        :root {{
            --bg: #f4f6f9;
            --card: #ffffff;
            --text: #1f2937;
            --muted: #6b7280;
            --accent: #e95420; /* Ubuntu Orange */
            --border: #e5e7eb;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 2rem;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}
        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
            border-bottom: 2px solid var(--border);
            padding-bottom: 1rem;
        }}
        h1 {{
            margin: 0;
            font-size: 1.5rem;
        }}
        .btn-refresh {{
            background-color: var(--accent);
            color: white;
            border: none;
            padding: 0.6rem 1.2rem;
            border-radius: 6px;
            font-size: 0.95rem;
            cursor: pointer;
            font-weight: 600;
            text-decoration: none;
        }}
        .btn-refresh:hover {{
            opacity: 0.9;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 1.25rem;
        }}
        .card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1.25rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }}
        .card h2 {{
            margin-top: 0;
            font-size: 1.1rem;
            color: var(--accent);
            border-bottom: 1px solid var(--border);
            padding-bottom: 0.5rem;
            margin-bottom: 1rem;
        }}
        .row {{
            display: flex;
            justify-content: space-between;
            padding: 0.4rem 0;
            border-bottom: 1px dashed var(--border);
        }}
        .row:last-child {{
            border-bottom: none;
        }}
        .label {{
            font-weight: 600;
            color: var(--muted);
        }}
        .bar-bg {{
            width: 100%;
            background: #e5e7eb;
            height: 10px;
            border-radius: 5px;
            margin-top: 0.75rem;
            overflow: hidden;
        }}
        .bar-fill {{
            height: 100%;
            background: var(--accent);
        }}
        footer {{
            margin-top: 1.5rem;
            text-align: right;
            font-size: 0.85rem;
            color: var(--muted);
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Ubuntu System Information Dashboard</h1>
            <a href="/" class="btn-refresh">&#x21bb; Refresh</a>
        </header>

        <div class="grid">
            <section class="card">
                <h2>System &amp; OS</h2>
                <div class="row"><span class="label">Hostname</span><span>{hostname}</span></div>
                <div class="row"><span class="label">Operating System</span><span>{os_name}</span></div>
                <div class="row"><span class="label">Kernel Version</span><span>{kernel}</span></div>
                <div class="row"><span class="label">Architecture</span><span>{arch}</span></div>
            </section>

            <section class="card">
                <h2>Session &amp; Uptime</h2>
                <div class="row"><span class="label">Current User</span><span>{user}</span></div>
                <div class="row"><span class="label">System Uptime</span><span>{uptime}</span></div>
            </section>

            <section class="card">
                <h2>CPU Information</h2>
                <div class="row"><span class="label">Processor</span><span>{cpu['model']}</span></div>
                <div class="row"><span class="label">Logical Cores</span><span>{cpu['cores']}</span></div>
                <div class="row"><span class="label">Load Average</span><span>{cpu['load']}</span></div>
            </section>

            <section class="card">
                <h2>Memory (RAM)</h2>
                <div class="row"><span class="label">Total Memory</span><span>{mem['total']}</span></div>
                <div class="row"><span class="label">Used Memory</span><span>{mem['used']}</span></div>
                <div class="row"><span class="label">Available Memory</span><span>{mem['available']}</span></div>
                <div class="bar-bg"><div class="bar-fill" style="width: {mem['percent']}%;"></div></div>
            </section>

            <section class="card">
                <h2>Disk Space (/)</h2>
                <div class="row"><span class="label">Total Capacity</span><span>{disk['total']}</span></div>
                <div class="row"><span class="label">Used Space</span><span>{disk['used']}</span></div>
                <div class="row"><span class="label">Free Space</span><span>{disk['free']}</span></div>
                <div class="bar-bg"><div class="bar-fill" style="width: {disk['percent']}%;"></div></div>
            </section>
        </div>

        <footer>
            Last refreshed: {timestamp} (Read-Only Mode)
        </footer>
    </div>
</body>
</html>"""


class DashboardHandler(BaseHTTPRequestHandler):

  def do_GET(self):
    if self.path == "/":
      html = render_html().encode("utf-8")
      self.send_response(200)
      self.send_header("Content-Type", "text/html; charset=utf-8")
      self.send_header("Content-Length", str(len(html)))
      self.end_headers()
      self.wfile.write(html)
    else:
      self.send_error(404, "Not Found")

  def log_message(self, format, *args):
    # Suppress standard console request logs for cleaner terminal output
    pass


if __name__ == "__main__":
  server = HTTPServer((HOST, PORT), DashboardHandler)
  print(f"Dashboard running at http://{HOST}:{PORT} (Press Ctrl+C to stop)")
  try:
    server.serve_forever()
  except KeyboardInterrupt:
    print("\nShutting down dashboard.")
    server.server_close()