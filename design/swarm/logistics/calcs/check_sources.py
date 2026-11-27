"""Refresh the primary-source accessibility register without changing model inputs."""
from pathlib import Path
import re,json,concurrent.futures,urllib.request
root=Path(__file__).resolve().parents[1]
urls=list(dict.fromkeys(re.findall(r'\]\((https?[^ )]+)\)',(root/'notes/sources.md').read_text())))
def fetch(url):
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 source verification'})
        with urllib.request.urlopen(req,timeout=16) as r:
            sample=r.read(450)
            return {'url':url,'resolved':r.geturl(),'http_status':r.status,'type':r.headers.get_content_type(),'signature':sample[:12].hex()}
    except Exception as e:return {'url':url,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:rows=list(ex.map(fetch,urls))
(root/'out/source_access.json').write_text(json.dumps(dict(revision='r2',urls=rows),indent=2)+'\n')
