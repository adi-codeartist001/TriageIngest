"""Rows per chunk (1, 4, 8, 16) in the heavy path: chunk-only recall@5, SQL-only answers and MRR@10 on the test split.
OCR is not re-run: the OCR text saved by extract_with_ocr_log.py is reused.
usage (repo root): PYTHONPATH=src:scripts:paper python paper/acl/scripts/chunks_chunkonly.py <workdir>"""
import sys, json, numpy as np
sys.path.insert(0,'paper/acl/scripts')
import acl_analyses as A, pipeline as P, run_bench as R
d=A.load_split('test',sys.argv[1]); st=A.paper_hits(); n=len(d['units']); lv30,_,_=A.paper_plan(d,st,0.3)
cached={r['id']:r['ocr'] for r in d['res']}; orig_ocr,orig_rc=P.ocr,P.row_chunks; cur={}
P.ocr=lambda pg,psm,clean: cached[cur['id']][(psm,clean)]
qk={q['id']:q['qtype'] for q in d['qa'].values()}; out={}
def ev(res, lv):
    chunks,tables=[],[]
    for r,l in zip(res,lv): c=r['res'][R.PN[l]]; chunks+=c['chunks']; tables+=c['tables']
    idx=P.Index(chunks,tables,dense=False); ch={}; sq={}; mrr={}
    for q in d['qa'].values():
        top10=idx.search(q['q'],10); ch[q['id']]=int(any(P.ev(c,q) for c in top10[:5])); sq[q['id']]=int(idx.sql.lookup(q['q'])==q['gold'])
        mrr[q['id']]=next((1/(i+1) for i,c in enumerate(top10) if P.ev(c,q)),0.0)
    f=lambda h,t=None: float(np.mean([v for k,v in h.items() if t is None or qk[k]==t]))
    return dict(chunk_all=f(ch),chunk_fact=f(ch,'fact'),chunk_table=f(ch,'table'),sql_table=f(sq,'table'),mrr_all=f(mrr),mrr_fact=f(mrr,'fact'),mrr_table=f(mrr,'table'))
for per in (1,4,8,16):
    P.row_chunks=lambda prefix,ctx,header,rows,per=per: orig_rc(prefix,ctx,header,rows,per)
    heavy=[]
    for u,r in zip(d['units'],d['res']): cur['id']=u['id']; heavy.append(P.extract(u,'heavy'))
    res2=[dict(r,res=dict(r['res'],heavy=hv)) for r,hv in zip(d['res'],heavy)]
    out[per]=dict(heavy=ev(res2,[2]*n), routed30=ev(res2,lv30)); print(per,out[per],flush=True)
P.ocr,P.row_chunks=orig_ocr,orig_rc
out['fast']=ev(d['res'],[0]*n); print(out['fast'])
json.dump(out,open('paper/acl/results/chunks_chunkonly.json','w'),indent=1)
