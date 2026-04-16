"""On Windows, restart the app with Python 3.12 if Tcl/Tk is broken on the default interpreter."""
import os
import shutil
import subprocess
import sys


def maybe_relaunch_this_script():
    # Only try to relaunch if we haven't already
    if os.environ.get("REAL_MART_CHILD") == "1":
        return
    if sys.platform != "win32":
        return
    
    # Check if current environment is broken (can't load Tkinter)
    broken = False
    try:
        import tkinter as tk
        w = tk.Tk()
        w.withdraw()
        w.destroy()
    except Exception:
        broken = True
    
    if not broken:
        return

    # SILENT SEARCH: Find a working Python (like 3.12) and relaunch
    py_exec = shutil.which("python")
    py_launcher = shutil.which("py")
    script = os.path.abspath(sys.argv[0])
    root = os.path.dirname(script)
    
    candidates = []
    if py_launcher:
        candidates.append([py_launcher, "-3.12"])
    if py_exec and "Python314" not in py_exec:
        candidates.append([py_exec])
        
    for cmd in candidates:
        try:
            # Test candidate silently
            test_cmd = cmd + ["-c", "import tkinter as tk; w=tk.Tk(); w.withdraw(); w.destroy()"]
            # Redirect stderr to null to suppress the 'prefix' error message
            with open(os.devnull, 'w') as null:
                r = subprocess.run(test_cmd, stderr=null, stdout=null, timeout=4)
                if r.returncode == 0:
                    env = os.environ.copy()
                    env["REAL_MART_CHILD"] = "1"
                    # Relaunch script and EXIT the broken one
                    subprocess.Popen(cmd + [script] + sys.argv[1:], cwd=root, env=env)
                    sys.exit(0)
        except Exception:
            continue
    # If no relaunch works, just let it fail later
    return
