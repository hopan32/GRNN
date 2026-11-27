import json, urllib.request, datetime, pathlib, concurrent.futures
IDS=['4kc9-zrs2','mpqk-skis','3pjg-ncn9','veav-vj3r','39g5-gbp3','j57s-8rie','i2i8-9vjc']
def get(path):
    with urllib.request.urlopen('https://data.cityofnewyork.us/'+path,timeout=20) as r: return json.load(r)
def check(id):
    out={'id':id,'status':'Unavailable','title':None}
    try:
        m=get('api/views/'+id+'.json'); out['title']=m.get('name'); a=get('resource/'+id+'.json?$limit=1'); out['status']='Sample received' if isinstance(a,list) and a else 'Empty or unexpected response'
    except Exception as e: out['error']=str(e)
    return out
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool: sources=list(pool.map(check,IDS))
p=pathlib.Path('data/source-status.json');p.parent.mkdir(exist_ok=True);p.write_text(json.dumps({'generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':sources},indent=2))
