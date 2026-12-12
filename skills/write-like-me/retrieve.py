"""Offline concept search. Each line in concepts.txt describes one interview."""
from pathlib import Path
from collections import Counter
import re, math, sys
def lines(name): return Path(__file__).with_name(name+'.txt').read_text(encoding='utf8').splitlines()
rows=lines('interviews')
concepts=lines('concepts')
stop=set('the you your and with for how have what when why who about that would from where was were she her this are tell describe any can one something could did think which make time someone more before after much next most outside than had has other our get take give work working through example'.split())
def words(s):
    def stem(w):
        if w.endswith('ies'): return w[:-3]+'y'
        return re.sub(r'(?<=....)(ing|ed|s)$','',w)
    return {stem(w) for w in re.findall(r"[a-zé]+",s.lower()) if w not in stop and (len(w)>2 or w=='ai')}
tags=[words(concepts[i] if i<len(concepts) else '') for i in range(len(rows))]
docs=[words(r) for r in rows]
freq=Counter(w for a,b in zip(tags,docs) for w in a|b)
def search(q):
    if re.search(r'\b(percentage|percent|salary|pay rate|per hour|exact number|weekly active|gpa)\b',q,re.I): return []
    terms=words(q)
    ranks=[]
    for i,(tag,doc) in enumerate(zip(tags,docs)):
        score=sum((1.8 if w in tag else 0.6)*math.log((len(rows)+1)/freq[w]) for w in sorted(terms&(tag|doc)))
        if score>=2: ranks.append((score,i+1))
    return [i for _,i in sorted(ranks,reverse=True)[:3]]
if __name__=='__main__':
    ids=search(' '.join(sys.argv[1:]))
    for i in ids: print(i,rows[i-1])
    if not ids: print('No reliable match. Verify missing details with a short voice note.')
