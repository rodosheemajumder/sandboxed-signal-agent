import json, subprocess

RUNNER = """
import json, sys, io, math
job = json.load(sys.stdin)
real, sys.stdout = sys.stdout, io.StringIO()
env = {}
exec(job["code"], env)
history, out = [], []
for row in job["rows"]:
    history.append(row)
    value = float(env["signal"](row, history))
    out.append(value if math.isfinite(value) else 0.0)
real.write(json.dumps(out))
"""

def run_signal(code, rows):
    cmd = ["docker", "run", "-i", "--rm", "--network", "none", "--memory", "256m",
           "--cpus", "1", "--pids-limit", "64", "--read-only", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--user", "65534:65534",
           "python:3.12-slim", "timeout", "20", "python", "-c", RUNNER]
    p = subprocess.run(cmd, input=json.dumps({"code": code, "rows": rows}),
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-500:] or "stopped by sandbox limits")
    return json.loads(p.stdout)

def uses_future(code, rows, full):
    """Run again with the future removed. Honest code gives the same answers."""
    for cut in (len(rows) // 3, len(rows) // 2):
        if run_signal(code, rows[:cut]) != full[:cut]:
            return True
    return False