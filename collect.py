import json, pathlib, datetime, urllib.request, urllib.parse
p=pathlib.Path('data/history.json'); p.parent.mkdir(exist_ok=True)
h=json.loads(p.read_text()) if p.exists() else []
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
entry={'retrieved_at':now,'status':'error'}
try:
 q=urllib.parse.urlencode({'$select':'max(date_of_census) as latest'})
 base='https://data.cityofnewyork.us/resource/3pjg-ncn9.json?'
 def get(q):
  with urllib.request.urlopen(base+urllib.parse.urlencode(q),timeout=30) as r:return json.load(r)
 date=get({'$select':'max(date_of_census) as latest'})[0]['latest']
 if not date or not all(c in '0123456789T:.+-Z' for c in date):raise ValueError('Invalid date')
 rows=get({'$where':"date_of_census='"+date+"'",'$limit':1000})
 if not rows or len(rows)>=1000:raise ValueError('Empty or potentially truncated result')
 entry.update(status='ok',reference_period=date,records=rows,source='https://data.cityofnewyork.us/d/3pjg-ncn9')
except Exception as e:entry['error']=str(e)
h.append(entry);p.write_text(json.dumps(h,indent=2)+'\n')
