import urllib.parse, json, pathlib, datetime, urllib.request, concurrent.futures
SOURCES=[('food_gap','4kc9-zrs2','data.cityofnewyork.us','Emergency Food Supply Gap'),('food_program','mpqk-skis','data.cityofnewyork.us','Community Food Connection'),('housing','3pjg-ncn9','data.cityofnewyork.us','DHS Homeless Shelter Census'),('housing_district','veav-vj3r','data.cityofnewyork.us','Individual Census by Borough'),('budget','39g5-gbp3','data.cityofnewyork.us','Expense Budget Funding'),('budget_actuals','nrik-v7ws','data.cityofnewyork.us','Expense Actuals By Funding Source'),('health_candidate','vn5v-hh5r','health.data.ny.gov','Health Facility General Information')]
def get(host,path):
    with urllib.request.urlopen('https://'+host+'/'+path,timeout=35) as r:return json.load(r)
def collect(item):
    sector,id,host,expected=item
    out={'sector':sector,'id':id,'source':'https://'+host+'/d/'+id,'status':'error'}
    try:
        try:m=get(host,'api/views/'+id+'.json')
        except Exception:m=get(host,'api/views/'+id)
        if expected.casefold() not in m['name'].casefold():raise ValueError('Unexpected dataset title: '+m['name'])
        out.update(title=m['name'],description=m.get('description',''),provider=m.get('attribution'),rows_updated_at=m.get('rowsUpdatedAt'),columns=[{'field':c.get('fieldName'),'label':c.get('name'),'type':c.get('dataTypeName')} for c in m.get('columns',[])])
        if sector in ('food_gap','housing_district','health_candidate'):
            base='resource/'+id+'.json?'
            def query(**params):return get(host,base+urllib.parse.urlencode(params))
            if sector=='food_gap':
                period=query(**{'$select':'max(year) as latest'})[0]['latest']
                if not str(period).isdigit():raise ValueError('Invalid reporting year')
                where='year = '+str(period)
                note='All published records for latest year; not proof of coverage of every NYC neighborhood.'
            elif sector=='housing_district':
                period=query(**{'$select':'max(report_date) as latest'})[0]['latest']
                datetime.datetime.fromisoformat(period)
                where="report_date = '"+period+"'"
                note='Latest published date; census types must not be added together. Shelter location is not unmet housing demand.'
            else:
                period='Current published registry'
                where="upper(county) in ('BRONX','KINGS','NEW YORK','QUEENS','RICHMOND')"
                note='NYC county-filtered facility records; not capacity or unmet need.'
            expected_count=int(query(**{'$select':'count(*) as n','$where':where})[0]['n'])
            records=[]
            while len(records)<expected_count:
                page=query(**{'$where':where,'$order':':id','$limit':1000,'$offset':len(records)})
                if not page:raise ValueError('Incomplete pagination')
                records.extend(page)
            if len(records)!=expected_count:raise ValueError('Count mismatch')
            out.update(reference_period=period,expected_count=expected_count,scope_note=note)
        else:records=get(host,'resource/'+id+'.json?$limit=10')
        if not isinstance(records,list) or any(not isinstance(r,dict) for r in records):raise ValueError('Unexpected record format')
        out['records']=records;out['status']=('complete' if sector in ('food_gap','housing_district','health_candidate') else 'sample') if records else 'empty'
        if sector=='budget_actuals':out['scope_note']='Amounts in thousands of US dollars; actual spending, not allocations.'
    except Exception as e:out['error']=str(e)
    return out
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p:rows=list(p.map(collect,SOURCES))
    f=pathlib.Path('data/sectors.json');f.parent.mkdir(exist_ok=True);f.write_text(json.dumps({'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':rows},indent=2))
if __name__=='__main__':main()
