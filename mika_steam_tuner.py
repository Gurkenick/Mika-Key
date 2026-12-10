import os
import stat
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

WRAPPER_PATH = os.path.expanduser("~/.mika_steam_wrapper.sh")

def find_steam_dir() -> str:
    candidates = [
        os.path.expanduser("~/.steam/steam"),
        os.path.expanduser("~/.local/share/Steam"),
        os.path.expanduser("~/.var/app/com.valvesoftware.Steam/.local/share/Steam")
    ]
    for path in candidates:
        if os.path.isdir(path):
            return path
    return ""

def tune_steam_ecosystem():
    dna = CellCheckpointGuard().register_dna("MIKA_STEAM_TUNER", "PROTON_TANGENT_V1")
    cpu_cores = os.cpu_count() or 4
    tangent_threads = max(2, cpu_cores // 2)

    # 1. Zwei-Spuren-Sortierung fuer laufende Steam- & Proton-Prozesse
    game_procs = ["wine64-preloader", "wine-preloader", "reaper", "gamescope", "Enshrouded.exe"]
    ui_procs = ["steamwebhelper"]
    exp_count, park_count = 0, 0

    for name in game_procs:
        try:
            pids = subprocess.check_output(["pgrep", "-f", name], stderr=subprocess.DEVNULL, text=True).splitlines()
            for pid in pids:
                subprocess.run(["renice", "-n", "-6", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["ionice", "-c", "2", "-n", "0", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                exp_count += 1
        except Exception:
            pass

    for name in ui_procs:
        try:
            pids = subprocess.check_output(["pgrep", "-x", name], stderr=subprocess.DEVNULL, text=True).splitlines()
            for pid in pids:
                subprocess.run(["renice", "-n", "6", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["ionice", "-c", "3", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                park_count += 1
        except Exception:
            pass

    # 2. Steam Shader-Pre-Caching auf Tangenten-Kernzahl (50% CPU) optimieren
    steam_dir = find_steam_dir()
    cfg_status = "Kein lokaler Steam-Ordner gefunden (nur Wrapper erstellt)"
    if steam_dir:
        cfg_file = os.path.join(steam_dir, "steam_dev.cfg")
        cfg_lines = [
            "// MIKA Steam Tangent Config\n",
            f"unShaderBackgroundProcessingThreads {tangent_threads}\n",
            "@nClientDownloadEnableHTTP2PlatformLinux 1\n"
        ]
        with open(cfg_file, "w", encoding="utf-8") as f:
            f.writelines(cfg_lines)
        cfg_status = f"Aktiv ({tangent_threads}/{cpu_cores} Shader-Threads in steam_dev.cfg)"

    # 3. Proton-Startwrapper mit Treiber-Profil & Speicher-Hygiene erstellen
    wrapper_code = (
        "#!/usr/bin/env bash\n"
        "# MIKA Proton & Steam Launch Wrapper\n"
        "[ -f \"$HOME/.mika_driver_env\" ] && source \"$HOME/.mika_driver_env\"\n"
        "export DXVK_STATE_CACHE=1\n"
        "export VKD3D_SHADER_CACHE_PATH=\"$HOME/.cache/vkd3d\"\n"
        "exec \"$@\"\n"
    )
    with open(WRAPPER_PATH, "w", encoding="utf-8") as f:
        f.write(wrapper_code)
    os.chmod(WRAPPER_PATH, os.stat(WRAPPER_PATH).st_mode | stat.S_IEXEC)

    sig = UrspracheMessage("STEAM_TUNER", "PROTON_SYNC", f"THREADS_{tangent_threads}", f"EXP:{exp_count}|PARK:{park_count}", is_delta=True).signature

    print("=========================================================================")
    print(f" 🎮 MIKA STEAM- & PROTON-TUNER | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Steam-Pfad         : {steam_dir if steam_dir else 'Nicht aktiv'}")
    print(f"  Shader-Tangente    : {cfg_status}")
    print(f"  Live-Prozess-Spuren: {exp_count} Spiel-Prozesse (Express) | {park_count} WebHelper (Park-Spur)")
    print(f"  Proton-Wrapper     : {WRAPPER_PATH} (DXVK & NVIDIA GL Cache aktiv)")
    print("-------------------------------------------------------------------------")
    print("  Steam-Startoption  : ~/.mika_steam_wrapper.sh %command%")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    tune_steam_ecosystem()
