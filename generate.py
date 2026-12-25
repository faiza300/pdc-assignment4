import random, sys
from array import array

reg, n = sys.argv[1], int(sys.argv[2])
random.seed(int(reg))                       # same Reg# gives same data

rows = array('q')                           # one integer per record saves memory
for sid in range(1, n // 5 + 1):
    cls = random.randint(1, 20)
    for course in random.sample(range(1, 41), 5):
        marks = random.randint(0, 100)
        rows.append(sid*10_000_000 + cls*100_000 + course*1000 + marks)
random.shuffle(rows)

with open("input.csv", "w") as f:
    f.write("student_id,class_id,course_code,credit_hours,marks\n")
    for r in rows:
        sid, x = divmod(r, 10_000_000)
        cls, x = divmod(x, 100_000)
        course, marks = divmod(x, 1000)
        f.write(f"{sid},{cls},C{course:02d},{course % 4 + 1},{marks}\n")
