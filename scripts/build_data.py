"""Build the distribution from pinned official O*NET source files."""
import csv, hashlib, json, pathlib, sys, urllib.request
NAMES = ('essential_skills', 'transferable_skills', 'knowledge', 'occupation_data')
BASE = 'https://www.onetcenter.org/dl_files/database/db_31_1_csv/'
ROOT = pathlib.Path(__file__).resolve().parents[1]
def build(path):
    path = pathlib.Path(path)
    roles, features, raw, manifest = {}, {}, {}, {}
    for name in NAMES:
        file = path / (name + '.csv')
        if not file.exists():
            urllib.request.urlretrieve(BASE + file.name, file)
        data = file.read_bytes()
        with file.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        manifest[name] = {'url': BASE+file.name,'sha256':hashlib.sha256(data).hexdigest(),'rows':len(rows)}
        for row in rows:
            code, title = row['O*NET-SOC Code'], row['Title']
            roles[code] = title
            if name == 'occupation_data' or row['Scale ID'] not in ('IM','LV'): continue
            feature, scale = row['Element ID'], row['Scale ID']
            features[feature] = [row['Element Name'],name.replace('_',' ')]
            if row['Recommend Suppress']=='Y' or row['Not Relevant']=='Y' or not row['Data Value']: continue
            key = (code, feature, scale)
            if key in raw: raise ValueError('Duplicate measurement: '+repr(key))
            v = float(row['Data Value'])
            assert (1 <= v <= 5) if scale == 'IM' else (0 <= v <= 7)
            raw[key] = v
    keys = sorted(features)
    entries=[]
    for code, title in sorted(roles.items()):
        scores = [[raw.get((code,k,'IM')),raw.get((code,k,'LV'))] for k in keys]
        if any(a is not None and b is not None for a,b in scores):
            entries.append([code,title,scores])
    output={'release':'31.1','sources':manifest,'features':[[k,*features[k]] for k in keys],'roles':entries}
    assert len(keys)==68 and len(entries)==910, (len(keys),len(entries))
    content=json.dumps(output,ensure_ascii=False,separators=(',',':'))
    (ROOT/'skillbridge/data/onet.json').write_text(content+'\n',encoding='utf-8')
    (ROOT/'docs/data.js').write_text('window.SKILLBRIDGE_DATA='+content+';\n',encoding='utf-8')
    print(f'{len(entries)} roles; {len(keys)} features; {len(content):,} bytes')
if __name__=='__main__': build(sys.argv[1] if len(sys.argv)>1 else ROOT/'raw')
