import baseline,retrieve
from pathlib import Path
out=['# Interview retrieval test','Two offline methods. Each prompt has one intended source, chosen by the author. Other interviews may also fit. A gap means the archive lacks the requested information. A hit tests retrieval only, not draft quality. The original and fresh sets were visible during development. The second uses different wording and is not a blind validation. Followup was written after freezing the index by the same author, without further tuning.']
for name in ('original','fresh','followup'):
    data=[(int(x),q) for x,q in (s.split('|') for s in Path(__file__).with_name(name+'.txt').read_text().splitlines())]
    out.append('## '+name.title())
    for m in (baseline,retrieve):
        res=[(x,m.search(q)) for x,q in data]
        a=[(x,r) for x,r in res if x]
        b=[r for x,r in res if not x]
        s=f'{m.__name__} · first {sum(r[:1]==[x] for x,r in a)}/{len(a)} · top three {sum(x in r for x,r in a)}/{len(a)} · gaps left unanswered {sum(not r for r in b)}/{len(b)}'
        print(name,s);out.append(s)
    table=['| Prompt | Target | Baseline | Concepts |','|---|---|---|---|']
    for x,q in data:
        r=retrieve.search(q)
        if (x and x not in r) or (not x and r):print('miss',x,q,r)
        table.append(f'| {q} | {x or "gap"} | {baseline.search(q)} | {r} |')
    out.append('\n'.join(table))
Path('Retrieval-Test.md').write_text('\n\n'.join(out)+'\n')
