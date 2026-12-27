"""Directional overlap in occupational requirements, not a hiring predictor."""
import json
from functools import lru_cache
from pathlib import Path
@lru_cache(maxsize=1)
def load():
    return json.loads((Path(__file__).parent/'data'/'onet.json').read_text(encoding='utf-8'))
def resolve(data, query):
    q=query.strip().casefold()
    exact=[r for r in data['roles'] if q in (r[0].casefold(),r[1].casefold())]
    matches=exact or [r for r in data['roles'] if q in r[1].casefold()]
    if len(matches)!=1:
        raise ValueError(f'{query!r}: '+('no matches' if not matches else 'multiple matches: '+', '.join(f'{r[0]} {r[1]}' for r in matches[:8])))
    return matches[0]
def compare(data, source, target, minimum_coverage=.8):
    if not 0<=minimum_coverage<=1: raise ValueError('minimum coverage must be in [0,1]')
    total=covered=deficit=0.
    gaps=[]; missing=0
    for feature, s, t in zip(data['features'],source[2],target[2],strict=True):
        ti,tl=t; si,sl=s
        if ti is None or tl is None or tl<=0: continue
        w=ti/5
        total += w*tl
        if si is None or sl is None: missing+=1; continue
        covered+=w*tl
        short=max(0,tl-sl)
        deficit+=w*short
        if short:
            gaps.append({'feature_id':feature[0],'name':feature[1],'category':feature[2],
                         'source_level':sl,'target_level':tl,'target_importance':ti,
                         'shortfall':short,'priority':w*short})
    coverage=covered/total if total else 0.
    score=100*(1-deficit/covered) if covered and coverage>=minimum_coverage else None
    gaps.sort(key=lambda g:(-g['priority'],g['feature_id']))
    return {'source':source[0],'target':target[0],'score':score,'coverage':100*coverage,'missing_target_features':missing,'gaps':gaps}
def rank(data,source,query='',minimum_coverage=.8):
    results=[]
    for target in data['roles']:
        if target[0]==source[0] or query.casefold() not in target[1].casefold(): continue
        result=compare(data,source,target,minimum_coverage)
        if result['score'] is not None:
            results.append({'code':target[0],'title':target[1],'score':result['score'],'coverage':result['coverage']})
    return sorted(results,key=lambda r:(-r['score'],-r['coverage'],r['code']))
