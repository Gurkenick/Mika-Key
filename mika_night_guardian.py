import os, sys, time, signal, datetime
from mika_solar_triad_shadows import compute_triad_shadows
from mika_seamless_compiler import seamless_compile_all
from mika_chess_trainer import train_blocked
from mika_water_medium import compute_water_reference

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
RUN = True

def stop(s, f):
    global RUN; RUN = False
    if os.path.exists(PID_FILE): os.remove(PID_FILE)
    sys.exit(0)

signal.signal(signal.SIGTERM, stop); signal.signal(signal.SIGINT, stop)

if __name__ == "__main__":
    open(PID_FILE, "w").write(str(os.getpid()))
    open(LOG_FILE, "a").write(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 🌙 MIKA Nachtmodus aktiv (Fluester-Takt, 0 Popups)\n")
    while RUN:
        compute_triad_shadows(quiet=True)
        seamless_compile_all(quiet=True)
        train_blocked(10)
        compute_water_reference()
        time.sleep(300)
