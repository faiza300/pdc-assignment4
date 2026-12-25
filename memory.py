import subprocess, sys, time, psutil

proc = psutil.Popen(["python3"] + sys.argv[1:], stdout=subprocess.DEVNULL)
peak = 0
while proc.poll() is None:
    total = 0
    try:
        for p in [proc] + proc.children(recursive=True):
            total += p.memory_info().rss
    except psutil.NoSuchProcess:
        pass
    peak = max(peak, total)
    time.sleep(0.02)
print(f"Peak memory (all processes): {peak / 1024**2:.0f} MB")
