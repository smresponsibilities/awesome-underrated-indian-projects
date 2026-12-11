import json, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from validate import load

def check(url):
    for attempt in range(2):
        try:
            with urlopen(Request(url, headers={'User-Agent':'DirectoryLinkReview/1.0'}, method='HEAD'), timeout=10) as res:
                return {'url':url,'status':res.status,'final_url':res.url,'review':'redirect' if res.url != url else 'reachable'}
        except HTTPError as e:
            status=e.code
            if status in (429,503) and attempt == 0:
                try: delay=min(30, max(2,int(e.headers.get('Retry-After','2'))))
                except ValueError: delay=2
                time.sleep(delay); continue
            return {'url':url,'status':status,'review': 'possible-broken' if status in (404,410) else 'manual-review'}
        except (URLError, TimeoutError):
            if attempt == 0:
                time.sleep(2); continue
            return {'url':url,'status':None,'review':'temporary-or-network'}
if __name__ == '__main__':
    for url in sorted({e[k] for e in load('entries.json') for k in ('url','primary_source','affiliation_source')}):
        print(json.dumps(check(url)), flush=True)
        time.sleep(1)
