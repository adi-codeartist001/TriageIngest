import csv, random, collections, json, sys
R='/sessions/amazing-practical-noether/mnt/RAG_INGESTION/results/real/real/'
Q=list(csv.DictReader(open(R+'questions.csv')))
P=list(csv.DictReader(open(R+'pages.csv')))
print('questions',len(Q),'docs',len(set(q['doc'] for q in Q)))
cols=['found_fast_everywhere','found_medium_everywhere','found_heavy_everywhere','found_routed@0.15','found_routed@0.3']
for c in cols: print(c, round(sum(int(q[c]) for q in Q)/len(Q),3))
# bootstrap over docs
def boot(a,b,n=2000,seed=0):
    by=collections.defaultdict(list)
    for q in Q: by[q['doc']].append(int(q[a])-int(q[b]))
    docs=list(by); rng=random.Random(seed); N=len(Q); ds=[]
    for _ in range(n):
        s=[];
        for _ in docs: s+=by[rng.choice(docs)]
        ds.append(sum(s)/len(s))
    ds.sort(); d=sum(int(q[a])-int(q[b]) for q in Q)/N
    return round(d,3), round(ds[int(.025*n)],3), round(ds[int(.975*n)-1],3)
for a,b in [('found_heavy_everywhere','found_fast_everywhere'),('found_routed@0.3','found_fast_everywhere'),('found_routed@0.3','found_heavy_everywhere'),('found_medium_everywhere','found_fast_everywhere'),('found_routed@0.15','found_fast_everywhere')]:
    print(a,'-',b,boot(a,b))
# page text layer
pg={(p['doc'],int(p['page'])):p for p in P}
print('pages',len(P),'no text layer',sum(1 for p in P if float(p['has_text'])==0))
print('page kinds',collections.Counter(p['kind'] for p in P))
# questions on pages w/o text layer
def pinfo(q):
    # page in questions.csv is 1-based? check
    return pg.get((q['doc'],int(q['page'])))
miss=sum(1 for q in Q if pinfo(q) is None); print('unmatched q->page',miss)
grp=collections.defaultdict(lambda: collections.Counter())
for q in Q:
    p=pinfo(q); nt = 'notext' if float(p['has_text'])==0 else 'text'
    g=grp[nt]; g['n']+=1
    for c in cols: g[c]+=int(q[c])
for k,g in grp.items(): print(k, g['n'], {c.replace('found_',''):round(g[c]/g['n'],3) for c in cols})
# evidence type
grp=collections.defaultdict(lambda: collections.Counter())
for q in Q:
    g=grp[q['evidence_type']]; g['n']+=1
    for c in cols: g[c]+=int(q[c])
for k,g in grp.items(): print('ev',k, g['n'], {c.replace('found_',''):round(g[c]/g['n'],3) for c in cols})
grp=collections.defaultdict(lambda: collections.Counter())
for q in Q:
    g=grp[q['domain']]; g['n']+=1
    for c in cols: g[c]+=int(q[c])
for k,g in sorted(grp.items()): print('dom',k, g['n'], {c.replace('found_',''):round(g[c]/g['n'],3) for c in cols})
# heavy misses
hm=[q for q in Q if q['found_heavy_everywhere']=='0']
print('heavy misses',len(hm), 'rank dist',collections.Counter(q['heavy_first_correct_rank'] for q in hm))
print('heavy misses on notext pages', sum(1 for q in hm if float(pinfo(q)['has_text'])==0))
# parse f1 by text layer
for nt in [1.0,0.0]:
    ps=[p for p in P if float(p['has_text'])==nt]
    print('has_text',nt,len(ps),{k:round(sum(float(p['parse_f1_'+k]) for p in ps)/len(ps),3) for k in ['fast','medium','heavy']})
print('pages with questions',sum(1 for p in P if int(p['questions'])>0), 'notext with q', sum(1 for p in P if int(p['questions'])>0 and float(p['has_text'])==0))
# routing at 0.3: notext pages sent heavy
nt=[p for p in P if float(p['has_text'])==0]
print('notext pages heavy@0.3', sum(1 for p in nt if p['path@real@0.3']=='heavy'), 'text pages heavy@0.3', sum(1 for p in P if float(p['has_text'])==1 and p['path@real@0.3']=='heavy'))
print('sec heavy notext', round(sum(float(p['sec_heavy']) for p in nt),1), 'sec heavy all', round(sum(float(p['sec_heavy']) for p in P),1))
