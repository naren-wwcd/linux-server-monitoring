import os
import socket
import time
from datetime import datetime
import psutil
import requests

API_URL = os.getenv("API_URL", "http://localhost:8080/api/metrics")
HOSTNAME = os.getenv("SERVER_HOSTNAME", socket.gethostname())
INTERVAL_SECONDS = int(os.getenv("INTERVAL_SECONDS", "10"))
BYTES_IN_GB = 1024 ** 3
BYTES_IN_MB = 1024 ** 2

def collect_metrics() -> dict:
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage("/" if os.name != "nt" else "C:\\")
    net = psutil.net_io_counters()
    uptime_hours = round((time.time() - psutil.boot_time()) / 3600, 2)

    return {
        "hostname": HOSTNAME,
        "timestamp": datetime.now().isoformat(),
        "cpu_percent": round(psutil.cpu_percent(interval=1), 2),
        "uptime_hours": uptime_hours,
        "process_count": len(psutil.pids()),
        "ram": {
            "percent": round(vm.percent, 2),
            "total_gb": round(vm.total / BYTES_IN_GB, 2),
            "used_gb": round(vm.used / BYTES_IN_GB, 2),
        },
        "disk": {
            "percent": round(disk.percent, 2),
            "total_gb": round(disk.total / BYTES_IN_GB, 2),
            "used_gb": round(disk.used / BYTES_IN_GB, 2),
            "free_gb": round(disk.free / BYTES_IN_GB, 2),
        },
        "network": {
            "sent_mb": round(net.bytes_sent / BYTES_IN_MB, 2),
            "received_mb": round(net.bytes_recv / BYTES_IN_MB, 2),
        },
    }

def main():
    print(f"Starting monitoring agent for '{HOSTNAME}' -> {API_URL} (every {INTERVAL_SECONDS}s)")
    while True:
        try:
            payload = collect_metrics()
            response = requests.post(API_URL, json=payload, timeout=5)
            response.raise_for_status()
            print(
                f"[{payload['timestamp']}] Sent metrics | "
                f"CPU: {payload['cpu_percent']}% | "
                f"RAM: {payload['ram']['percent']}% | "
                f"Disk: {payload['disk']['percent']}%"
            )
        except requests.RequestException as e:
            print(f"Failed to send metrics: {e}")

        time.sleep(INTERVAL_SECONDS)

if __name__ == "__main__":
    main()