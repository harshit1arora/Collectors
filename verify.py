import requests,io,zipfile,xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime,timezone,timedelta
from concurrent.futures import ThreadPoolExecutor
base='https://hyperprobe-internal.onrender.com'
static='https://harshit1arora.github.io/hyperprobe-reports/'
def fetch(url):
 r=requests.get(url,timeout=120)
 r.raise_for_status()
 return r
def sheet(data,num):
 z=zipfile.ZipFile(io.BytesIO(data))
 strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
 xml=ET.fromstring(z.read(f'xl/worksheets/sheet{num}.xml'))
 rel=f'xl/worksheets/_rels/sheet{num}.xml.rels'
 targets={x.get('Id'):x.get('Target') for x in ET.fromstring(z.read(rel))} if rel in z.namelist() else {}
 links={x.get('ref'):targets[x.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')] for x in xml.findall('.//{*}hyperlink')}
 def value(c):
  v=c.findtext('{*}v')
  return strings[int(v)] if v and c.get('t')=='s' else v or ''
 return [([value(c) for c in row],links.get('D'+row.get('r') if num!=1 else 'B'+row.get('r'))) for row in xml.findall('.//{*}row')[1:]]
def ist(i):return datetime.fromisoformat(i['startedAt']).astimezone(timezone(timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M IST')
import sys, time
zone = timezone(timedelta(hours=5,minutes=30))
if len(sys.argv)>1:
 for attempt in range(18):
  try:
   receipt=fetch(base+'/api/reports/daily/coverage').json()
   if receipt['asOfIST']==sys.argv[1] and receipt['published']:
    break
  except (requests.RequestException,ValueError,KeyError):
   pass
  time.sleep(20)
 else:
  raise SystemExit("Render has not switched to the new snapshot")
now=datetime.now(zone)
today=now.date().isoformat()
week=(now.date()-timedelta(days=6)).isoformat()
month=today[:8]+'01'
print('Checking',today)
items=fetch(base+'/api/incidents').json()
people={cid:c for c in fetch(base+'/api/prospects/table').json() for cid in c['aliases']}
def verify(name):
 start={'daily':today,'weekly':week,'today':today,'month':month,'all':''}[name.split()[0]]
 rows=[i for i in items if start<=ist(i)[:10]<=today and datetime.fromisoformat(i['startedAt'])<=now]
 if name in ('today','month','all'):
  r=requests.post(base+'/api/reports/leadership?period='+name,headers={'Origin':base},json={},timeout=120)
  r.raise_for_status()
  def expected(i):
   c=people.get(i['companyId'],{})
   return (c.get('name') or i['companyName'],i['title'],(c.get('cto') or {}).get('name',''),'',(c.get('vp') or {}).get('name',''),'',i['sourceUrl'])
  want=Counter(map(expected,rows))
  got=Counter((*vals,url) for vals,url in sheet(r.content,1))
 else:
  url={'daily':base+'/api/reports/daily/'+today,'weekly':base+'/api/reports/weekly','daily static':static+f'Hyperprobe-Daily-{today}.xlsx','weekly static':static+f'Hyperprobe-Weekly-{week}-to-{today}.xlsx'}[name]
  data=fetch(url).content
  want=Counter((i['companyName'],i['title'],ist(i),i['sourceUrl'],i['sourceUrl'],bool(i.get('timeEstimate'))) for i in rows)
  got=Counter((*vals[:4],url,n==4) for n in [3,4] for vals,url in sheet(data,n))
 print(name,len(rows),len({i['companyId'] for i in rows}),sum(bool(i.get('timeEstimate')) for i in rows),got.total(),'missing',(want-got).total(),'extra',(got-want).total(),flush=True)
 if want != got:
  raise ValueError(name+' differs from live incidents')
with ThreadPoolExecutor(2) as pool:list(pool.map(verify,['daily','weekly','today','month','all','daily static','weekly static']))
