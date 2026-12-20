import json
import itertools

# Wave 1 results report
p = '/home/hermes/.hermes/cache/spillover/call_3c1a893bce554371851926fe.txt'
d = json.load(open(p))
res = d.get('results', d if isinstance(d, list) else [])
for t in res:
    print("task {}: status={} exit={} error={!r}".format(
        t.get('task_index'), t.get('status'), t.get('exit_reason'), t.get('error')))
    print('   summary:', (t.get('summary') or '')[:240].replace('\n', ' / '))

# Dedup state shape
state_path = '/home/hermes/.hermes/skills/news-trend/scripts/posted_articles.json'
s = json.load(open(state_path))
print('\nstate entries:', len(s))
for k, v in itertools.islice(s.items(), 0, 2):
    print(' first sample:', k, '=>', repr(v))
items = list(s.items())
for k, v in items[-3:]:
    print(' last sample:', k, '=>', repr(v))
