"""Run every test file, at most two at a time."""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def run(f):
    t = time.time()
    r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True)
    return f.name, r.returncode, time.time() - t, r.stdout + r.stderr


with ThreadPoolExecutor(2) as ex:
    res = list(ex.map(run, sorted(Path(__file__).parent.glob("test_*.py"))))
for name, code, sec, log in res:
    print(f"== {name}: {'ok' if code == 0 else 'FAILED'} ({sec:.0f} s)\n{log}")
sys.exit(any(r[1] for r in res))
