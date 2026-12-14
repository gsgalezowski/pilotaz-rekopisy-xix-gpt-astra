import re,json,urllib.request,urllib.parse,time,html,sys
UA={'User-Agent':'Mozilla/5.0 (compatible; research)'}
def get(u,t=90):
    for i in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read(); time.sleep(1); return b
        except Exception as e: err=e; time.sleep(5)
    print('FAIL',u,err); return b''
def search(f,off=1,entity='story'):
    return get('https://europeana.transcribathon.eu/documents/?'+urllib.parse.urlencode({'entity':entity,'offset':off,'filter_query':json.dumps(f,ensure_ascii=False)})).decode('utf8','replace')
