import sys, os, time
from array import array

LETTERS = ["A","A-","B+","B","B-","C+","C","C-","F"]
POINTS  = [400,367,333,300,267,233,200,167,0]      # x100, so no floats
CUTS    = [85,80,75,70,65,60,55,50,0]
GRADE   = [next(i for i,c in enumerate(CUTS) if m >= c) for m in range(101)]

def load(path):
    sid, cls, crs, cr, mk = array('i'), array('B'), array('B'), array('B'), array('B')
    with open(path) as f:
        next(f)                                    # skip header
        for line in f:
            a, b, c, d, e = line.split(',')
            sid.append(int(a)); cls.append(int(b)); crs.append(int(c[1:]))
            cr.append(int(d)); mk.append(int(e))
    return sid, cls, crs, cr, mk

def accumulate(data, lo, hi, students):
    total = [0] * (students + 1)
    counts = [0] * (41 * 9)
    for s, c, k, h, m in zip(*(memoryview(col)[lo:hi] for col in data)):
        g = GRADE[m]
        counts[k*9 + g] += 1
        # one number holds three sums: weighted points, class, credit hours
        total[s] += POINTS[g]*h*1_000_000 + c*1000 + h
    return array('q', total), array('i', counts)

def group(total):
    classes = [[] for _ in range(21)]
    for s in range(1, len(total)):
        wp, rest = divmod(total[s], 1_000_000)
        c5, h = divmod(rest, 1000)                 # c5 = class_id x 5
        gpa = (2*wp + h) // (2*h)                  # exact round half-up
        classes[c5 // 5].append((s, gpa))
    return classes

def rank_class(rows):
    rows.sort(key=lambda r: (-r[1], r[0]))
    out, rank, prev = [], 0, None
    for i, (s, g) in enumerate(rows, 1):
        if g != prev:
            rank, prev = i, g
        out.append((s, g, rank))
    return out

def fmt(g):
    return f"{g//100}.{g%100:02d}"

def write(folder, ranked, counts):
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/gpa.csv", "w") as f:
        f.write("student_id,gpa\n")
        for s, g in sorted((s, g) for rows in ranked for s, g, _ in rows):
            f.write(f"{s},{fmt(g)}\n")
    with open(f"{folder}/ranks.csv", "w") as f:
        f.write("class_id,student_id,gpa,rank\n")
        for c, rows in enumerate(ranked, 1):
            for s, g, r in rows:
                f.write(f"{c},{s},{fmt(g)},{r}\n")
    with open(f"{folder}/distribution.csv", "w") as f:
        f.write("course_code,grade,count\n")
        for k in range(1, 41):
            for i, letter in enumerate(LETTERS):
                f.write(f"C{k:02d},{letter},{counts[k*9 + i]}\n")

if __name__ == "__main__":
    data = load(sys.argv[1])
    start = time.perf_counter()
    n = len(data[0])
    total, counts = accumulate(data, 0, n, n // 5)
    ranked = [rank_class(rows) for rows in group(total)[1:]]
    print(f"N={n} time={time.perf_counter() - start:.3f}")
    write("out_serial", ranked, counts)
