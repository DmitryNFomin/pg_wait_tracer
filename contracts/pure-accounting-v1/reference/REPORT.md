# Reference evaluation report
Status arrays follow zero-based window order; scenarios follow numeric filename order.
01: 1 windows [OK] | 02: 4 windows [OK,OK,OK,OK] | 03: 1 windows [OK]
04: 3 windows [OK,OK,OK] | 05: 3 windows [OK,OK,OK] | 06: 2 windows [OK,OK]
07: 3 windows [OK,OK,OK] | 08: 3 windows [OK,OK,OK] | 09: 3 windows [OK,OK,OK]
10: 3 windows [OK,OK,OK] | 11: 3 windows [OK,OK,OK] | 12: 2 windows [OK,OK]
13: 3 windows [OK,OK,OK] | 14: 2 windows [OK,OK] | 15: 2 windows [OK,OK]
16: 2 windows [OK,OK] | 17: 1 windows [OK] | 18: 1 windows [OK]
19: 2 windows [OK,OK] | 20: 1 windows [OK] | 21: 4 windows [OK,OK,OK,OK]
22: 1 windows [OK] | 23: 2 windows [OK,OK] | 24: 2 windows [OK,OK]
25: 2 windows [OK,OK] | 26: 3 windows [OK,OK,OK] | 27: 4 windows [OK,OK,OK,OK]
28: 3 windows [OK,OK,OK] | 29: 2 windows [OK,OK] | 30: 3 windows [OK,OK,OK]
31: 2 windows [OK,OK] | 32: 2 windows [OK,OK] | 33: 3 windows [OK,OK,OK]
34: 3 windows [OK,OK,OK] | 35: 3 windows [OK,OK,OK] | 36: 1 windows [OK]
37: 3 windows [OK,OK,OK] | 38: 3 windows [OK,OK,OK] | 39: 1 windows [OK]
40: 2 windows [OK,OK] | 41: 2 windows [OK,OK] | 42: 3 windows [OK,OK,OK]
43: 2 windows [OK,OK] | 44: 4 windows [OK,OK,OK,OK] | 45: 1 windows [OK]
46: 1 windows [OK] | 47: 2 windows [OK,OK] | 48: 2 windows [OK,OK]
49: 2 windows [OK,OK] | 50: 3 windows [OK,OK,OK] | 51: 2 windows [OK,OK]
52: 3 windows [OK,OK,OK] | 53: 1 windows [OK] | 54: 2 windows [INVALID_STREAM,INVALID_STREAM]
55: 2 windows [INVALID_STREAM,INVALID_STREAM] | 56: 1 windows [INVALID_STREAM] | 57: 1 windows [INVALID_STREAM]
58: 8 windows [INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW,INVALID_WINDOW] | 59: 2 windows [INVALID_WINDOW,INVALID_WINDOW] | 60: 1 windows [INVALID_WINDOW]
61: 3 windows [OK,OK,OK] | 62: 3 windows [OK,OK,OK] | 63: 1 windows [OK]
64: 2 windows [OK,OK] | 65: 2 windows [OK,OK] | 66: 2 windows [OK,OK]
67: 2 windows [OK,OK] | 68: 4 windows [OK,OK,OK,OK] | 69: 2 windows [OK,OK]
70: 2 windows [OK,OK] | 71: 2 windows [OK,OK] | 72: 4 windows [OK,OK,OK,OK]
73: 3 windows [OK,OK,OK] | 74: 1 windows [OK] | 75: 1 windows [OK]
76: 2 windows [OK,OK] | 77: 1 windows [OK] | 78: 1 windows [OK]
79: 2 windows [OK,OK] | 80: 1 windows [OK] | 81: 4 windows [OK,OK,OK,OK]
82: 4 windows [OK,OK,OK,OK] | 83: 2 windows [OK,OK] | 84: 2 windows [OK,OK]
85: 4 windows [OK,OK,OK,OK] | 86: 2 windows [OK,OK] | 87: 4 windows [OK,OK,OK,OK]
88: 4 windows [OK,OK,OK,OK] | 89: 3 windows [OK,OK,OK] | 90: 3 windows [OK,OK,OK]
Total: 90 scenarios; 212 evaluations: 195 OK, 6 INVALID_STREAM, 11 INVALID_WINDOW.
Validation: both CLI modes agree for every scenario; partition, scheduler, counts, ordering, window-independent qualifications/subrow keys, and upstream nonmutation checked. Contract edge cases checked directly.
No accounting, stream, or waits contract sentence was judged undecided in its runtime domain; no supplied scenario required an ambiguity refusal.
General task ambiguities (not exercised by these fixtures; the evaluator refuses with exit 3 if encountered):
"2. `python3 -B accounting.py --all scenarios` runs every scenario in numeric filename order and writes results/<id>.json." For a filename without a leading number: sort lexically, or reject because no numeric ordering is defined.
"2. `python3 -B accounting.py --all scenarios` runs every scenario in numeric filename order and writes results/<id>.json." For an id that is not a single nonempty filename: encode it into a filename, or reject it; neither rule is supplied.
