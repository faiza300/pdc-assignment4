import subprocess, statistics, filecmp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def median_time(args):
    times = []
    for _ in range(5):
        out = subprocess.check_output(["python3"] + args, text=True)
        times.append(float(out.split("time=")[1]))
    print(args, "runs:", times)
    return statistics.median(times)

base = median_time(["serial.py", "input.csv"])
print(f"Serial median: {base:.3f} s")
workers, S, E = [1, 2, 4, 8], [], []
for p in workers:
    t = median_time(["parallel.py", "input.csv", str(p)])
    same = all(filecmp.cmp(f"out_serial/{f}", f"out_p{p}/{f}", shallow=False)
               for f in ("gpa.csv", "ranks.csv", "distribution.csv"))
    S.append(base / t); E.append(base / t / p)
    line = f"p={p} time={t:.3f} S={S[-1]:.2f} E={E[-1]:.2f} identical={same}"
    if p > 1:       # Karp-Flatt: experimental serial fraction
        line += f" serial_fraction={(1/S[-1] - 1/p) / (1 - 1/p):.2f}"
    print(line)

for name, values in (("speedup", S), ("efficiency", E)):
    plt.figure()
    plt.plot(workers, values, marker="o")
    plt.xlabel("Workers"); plt.ylabel(name.title()); plt.grid(True)
    plt.savefig(name + ".png")
