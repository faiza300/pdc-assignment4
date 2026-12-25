# Parallel Result Processing (Reg# 235146)

Run these commands in order:

```bash
python3 generate.py 235146 2400000
python3 serial.py input.csv
python3 parallel.py input.csv 4
diff -r out_serial out_p4
python3 benchmark.py
python3 memory.py parallel.py input.csv 4
```
