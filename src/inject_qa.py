"""Put the practice questions (questions.json: {sheet_id: [{q, pts, a:[...]}, ...]}) into the Emergency Kit page.
The question already written in each sheet's .q box stays question 1; these follow it in the carousel.
Usage: inject_qa.py <emergency.html> <questions.json>   (edits emergency.html in place)"""
import json
import re
import sys

page, qa = sys.argv[1:3]
s = open(page, encoding='utf-8').read()
data = json.load(open(qa, encoding='utf-8'))
blob = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
s, n = re.subn(r'(<script type="application/json" id="qa-data">).*?(</script>)', lambda m: m.group(1) + blob + m.group(2), s, count=1, flags=re.S)
assert n == 1, 'qa-data block not found'
open(page, 'w', encoding='utf-8').write(s)
print(f'questions: {sum(len(v) for v in data.values())} across {len(data)} sheets')
