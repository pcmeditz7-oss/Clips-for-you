# ep1_few.py OUT id ... : only some shots of the episode, as a film of their own (pictures only)
import json, sys
sys.path[:0] = ['ep1']
T = json.load(open('ep1/out/work/timeline.json')); ids = sys.argv[1:]; print(*[f'{i}:{s["id"]}:{round(s["t0"]*30)}-{round(s["t1"]*30)}' for i, s in enumerate(T['shots']) if any(s['id'] == q or s['id'].startswith(q + '.') for q in ids)])
