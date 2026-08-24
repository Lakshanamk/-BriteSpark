import os
import sys
import time
import subprocess
import signal

print("============================================================")
print("       NO WRONG DOOR PLATFORM - MASTER ALL-IN-ONE RUNNER    ")
print("   One resident. One view. Even when systems fail. (Day 2)  ")
print("============================================================")

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
processes = []

def cleanup(sig=None, frame=None):
    print("\nShutting down all microservices gracefully...")
    for p in processes:
        try:
            p.terminate()
            p.wait(timeout=2)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    print("All services stopped.")
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

# 1. Start Resident Index Mock (Port 8081)
print("[1/4] Starting Resident Index REST Service (Port 8081)...")
res_proc = subprocess.Popen(
    [sys.executable, "services/resident_index/main.py"],
    cwd=ROOT_DIR
)
processes.append(res_proc)

# 2. Start Benefits Register XML Mock (Port 8082 - 40% Failure Rate)
print("[2/4] Starting Benefits Register XML Service (Port 8082 - 40% Failure Rate)...")
ben_proc = subprocess.Popen(
    [sys.executable, "services/xml_service.py", "--port", "8082", "--failure-rate", "0.40"],
    cwd=ROOT_DIR
)
processes.append(ben_proc)

# 3. Start Backend Unified Integration API (Port 8000)
print("[3/4] Starting Unified Integration API (Port 8000)...")
backend_env = os.environ.copy()
backend_env["PYTHONPATH"] = os.path.join(ROOT_DIR, "backend")
backend_proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
    cwd=os.path.join(ROOT_DIR, "backend"),
    env=backend_env
)
processes.append(backend_proc)

# 4. Start Frontend Operations Dashboard (Port 5173)
print("[4/4] Starting Operations Dashboard (Port 5173)...")
npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
frontend_proc = subprocess.Popen(
    [npm_cmd, "run", "dev"],
    cwd=os.path.join(ROOT_DIR, "frontend")
)
processes.append(frontend_proc)

time.sleep(3)

print("\n============================================================")
print("  [OK] Resident Index     : http://localhost:8081")
print("  [OK] Benefits Register  : http://localhost:8082 (40% Fail)")
print("  [OK] Unified API        : http://localhost:8000")
print("  [OK] OpenAPI Docs       : http://localhost:8000/docs")
print("  [OK] Operations Dashboard: http://localhost:5173")
print("============================================================")
print("ALL 4 SERVICES ARE RUNNING IN THIS SINGLE TERMINAL WINDOW.")
print("Press CTRL+C to stop all services.\n")

try:
    while True:
        time.sleep(1)
        for p in processes:
            if p.poll() is not None:
                print(f"Warning: Service process PID {p.pid} exited with code {p.returncode}")
except KeyboardInterrupt:
    cleanup()
