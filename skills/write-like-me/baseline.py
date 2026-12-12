"""Local search. Run python3 retrieve.py "question" from this folder."""
import re,sys,math,collections,pathlib
rows=pathlib.Path(__file__).with_name('interviews.txt').read_text().splitlines()
def words(s):
    return {w.rstrip('s') for w in re.findall('[a-z]+',s.lower()) if len(w)>2 and w not in 'the you your and with for how have what when why who about that would from where was were she her this are tell describe'.split()}
docs=[words(r) for r in rows]
df=collections.Counter(w for d in docs for w in d)
def search(q):
    terms=words(q)
    scores=[]
    for i,d in enumerate(docs):
        title=words(rows[i].split('|')[0])
        score=sum(math.log(31/df[w])*(2 if w in title else 1) for w in sorted(terms&d))
        if score: scores.append((score,i+1))
    return [i for _,i in sorted(scores,reverse=True)[:3]]
if __name__=='__main__':
    ids=search(' '.join(sys.argv[1:]))
    for i in ids: print(i,rows[i-1])
    if not ids: print('No keyword match. Ask for a short voice note.')
