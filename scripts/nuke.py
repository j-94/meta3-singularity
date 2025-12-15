import os
import signal
import subprocess

def nuke():
    print("☢️ INITIATING SYSTEM PURGE ☢️")
    
    # 1. Find PIDs
    targets = ["one-engine", "python3", "cargo", "node", "tail", "curl"]
    pids = []
    
    try:
        # Use ps via subprocess
        out = subprocess.check_output(["ps", "-A", "-o", "pid,command"], text=True)
        for line in out.splitlines():
            for t in targets:
                if t in line:
                    try:
                        pid = int(line.split()[0])
                        if pid != os.getpid(): # Don't kill self
                            pids.append(pid)
                    except:
                        pass
    except Exception as e:
        print(f"PS failed: {e}")

    # 2. Kill PIDs
    pids = list(set(pids)) # Unique
    print(f"Found {len(pids)} targets: {pids}")
    
    for pid in pids:
        try:
            print(f"Killing {pid}...")
            os.kill(pid, signal.SIGKILL)
        except Exception as e:
            print(f"Failed to kill {pid}: {e}")

    print("✅ Purge Complete.")

if __name__ == "__main__":
    nuke()
