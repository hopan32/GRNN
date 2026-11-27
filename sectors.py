import json, pathlib, datetime, urllib.request, concurrent.futures
SOURCES={'food_gap':'4kc9-zrs2','food_program':'mpqk-skis','housing':'3pjg-ncn9','housing_district':'veav-vj3r','budget':'39g5-bgp3','health_candidate':'i2i8-9vjc'}
def get(path):
    with urllib.request.urlopen('https://data.cityofnewyork.us/'+path,timeout=35) as r: return json.load(r)
def collect(item):
    sector,id=item
    out={'sector':sector,'id':id,'source':'https://data.cityofnewyork.us/d/'+id,'status':'error'}
    try:
        m=get('api/views/'+id+'.json');out['title']=m['name'];out['description']=m.get('description','');out['columns']=[{'field':c.get('fieldName'),'label':c.get('name'),'type':c.get('dataTypeName')} for c in m.get('columns',[])];out['records']=get('resource/'+id+'.json?$limit=10');out['status']='sample' if out['records'] else 'empty'
    except Exception as e:out['error']=str(e)
    return out
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p: rows=list(p.map(collect,SOURCES.items()))
    f=pathlib.Path('data/sectors.json');f.parent.mkdir(exist_ok=True);f.write_text(json.dumps({'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':rows},indent=2))
if __name__=='__main__':main()
