import sys, time
import multiprocessing as mp
from array import array
from operator import add
from concurrent.futures import ProcessPoolExecutor
from serial import load, accumulate, write

DATA = None          # workers inherit this through fork (not pickled)

def work(job):                       # stage 1: one chunk of records
    lo, hi, students = job
    return accumulate(DATA, lo, hi, students)

def gpa_chunk(job):                  # stage 2: GPAs of one block of students
    first, total = job
    classes = [array('q') for _ in range(20)]
    for s, packed in enumerate(total, first):
        wp, rest = divmod(packed, 1_000_000)
        c5, h = divmod(rest, 1000)
        gpa = (2*wp + h) // (2*h)    # exact round half-up
        # one integer: sorting it gives highest GPA first, then student_id
        classes[c5//5 - 1].append((400 - gpa)*10_000_000 + s)
    return classes

def rank_keys(keys):                 # stage 3: rank one class
    keys = sorted(keys)
    ranks, rank, prev = array('i'), 0, None
    for i, k in enumerate(keys, 1):
        g = k // 10_000_000
        if g != prev:
            rank, prev = i, g
        ranks.append(rank)
    return array('q', keys), ranks

if __name__ == "__main__":
    DATA = load(sys.argv[1])
    p = int(sys.argv[2])

    start = time.perf_counter()
    n = len(DATA[0])
    students = n // 5
    jobs = [(n*i//p, n*(i+1)//p, students) for i in range(p)]
    with ProcessPoolExecutor(p, mp_context=mp.get_context("fork")) as pool:
        parts = list(pool.map(work, jobs))
        total, counts = parts[0]                         # merge (serial)
        for t, c in parts[1:]:
            total = array('q', map(add, total, t))
            counts = array('i', map(add, counts, c))
        cuts = [1 + students*i//p for i in range(p + 1)]
        blocks = [(a, total[a:b]) for a, b in zip(cuts, cuts[1:])]
        found = list(pool.map(gpa_chunk, blocks))
        classes = []
        for c in range(20):
            keys = array('q')
            for f in found:
                keys += f[c]
            classes.append(keys)
        results = list(pool.map(rank_keys, classes))
    print(f"N={n} time={time.perf_counter() - start:.3f}")

    ranked = [[(k % 10_000_000, 400 - k//10_000_000, r) for k, r in zip(keys, ranks)]
              for keys, ranks in results]
    write(f"out_p{p}", ranked, counts)
