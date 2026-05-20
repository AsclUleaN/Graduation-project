import socket
import struct
import psutil
import signal
import sys

def find_and_kill_process_on_port(port):
    killed = []
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            connections = proc.info['connections']
            if connections:
                for conn in connections:
                    if hasattr(conn, 'laddr') and conn.laddr.port == port:
                        print(f"Found process {proc.info['name']} (PID: {proc.info['pid']}) on port {port}")
                        try:
                            proc.kill()
                            killed.append(proc.info['pid'])
                            print(f"Killed process {proc.info['pid']}")
                        except Exception as e:
                            print(f"Failed to kill {proc.info['pid']}: {e}")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return killed

if __name__ == "__main__":
    port = 8000
    print(f"Searching for processes using port {port}...")
    killed = find_and_kill_process_on_port(port)
    if killed:
        print(f"Successfully killed {len(killed)} process(es)")
    else:
        print(f"No process found using port {port}")