import argparse, csv, json, sys
from .engine import load,resolve,compare,rank
def main():
    p=argparse.ArgumentParser(description='Explore directional O*NET occupational skill gaps.')
    sub=p.add_subparsers(dest='command',required=True)
    ls=sub.add_parser('list'); ls.add_argument('search',nargs='?',default='')
    c=sub.add_parser('compare'); c.add_argument('source');c.add_argument('target');c.add_argument('--top',type=int,default=10);c.add_argument('--format',choices=['text','json','csv'],default='text')
    r=sub.add_parser('rank');r.add_argument('source');r.add_argument('--search',default='');r.add_argument('--limit',type=int,default=10)
    a=p.parse_args();d=load()
    try:
        if a.command=='list':
            for code,title,_ in d['roles']:
                if a.search.casefold() in (code+' '+title).casefold(): print(code,title)
        elif a.command=='rank':
            for item in rank(d,resolve(d,a.source),a.search)[:max(0,a.limit)]:
                print(f"{item['score']:6.1f}% | {item['coverage']:6.1f}% coverage | {item['code']} {item['title']}")
        else:
            result=compare(d,resolve(d,a.source),resolve(d,a.target));gaps=result['gaps'][:max(0,a.top)]
            if a.format=='json': print(json.dumps({**result,'gaps':gaps},indent=2))
            elif a.format=='csv':
                w=csv.DictWriter(sys.stdout,fieldnames=['feature_id','name','category','source_level','target_level','target_importance','shortfall','priority']);w.writeheader();w.writerows(gaps)
            else:
                score=result['score']; label=f'{score:.1f}%' if score is not None else 'insufficient coverage'
                print(f"Directional fit: {label} | Coverage: {result['coverage']:.1f}%")
                print('Priority gaps (level scale 0–7):')
                for g in gaps: print(f"{(g['name']+' ('+g['category']+')'):<48} {g['source_level']:.2f} → {g['target_level']:.2f} | priority {g['priority']:.3f}")
    except ValueError as e: p.error(str(e))
if __name__=='__main__': main()
