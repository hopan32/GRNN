import json, pathlib, math, datetime
root=pathlib.Path(__file__).parent
records=[]
for p in sorted((root/'observations').glob('*.json')):
 d=json.loads(p.read_text()); required=['geography','metric','unit','value','source','start','end']
 if any(k not in d for k in required): raise ValueError(f'{p}: missing fields')
 if not isinstance(d['value'],(int,float)) or isinstance(d['value'],bool) or not math.isfinite(d['value']) or d['value']<0: raise ValueError(f'{p}: invalid value')
 if datetime.date.fromisoformat(d['start'])>datetime.date.fromisoformat(d['end']): raise ValueError(f'{p}: invalid period')
 if not d['source'].startswith('https://'): raise ValueError(f'{p}: source must be HTTPS')
 records.append({k:d[k] for k in required}|{'verification':'reviewed_submission_not_independently_validated','id':p.stem})
(root/'data').mkdir(exist_ok=True)
(root/'data/registry.json').write_text(json.dumps({'schema_version':1,'records':records},indent=2)+'\n')
