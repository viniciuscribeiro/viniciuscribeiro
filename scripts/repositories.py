"""One primary language per public owner repository, including forks."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import json, os, subprocess
from visuals import doc,label,write

def fetch(owner):
    rows=json.loads(subprocess.check_output(['gh','api','--paginate','--slurp',f'users/{owner}/repos?type=owner&per_page=100'],text=True))
    repos=[r for page in rows for r in page if not r['private'] and r['owner']['login'].lower()==owner.lower()]
    if not repos:raise ValueError('Missing repository data')
    return dict(through=datetime.now(timezone.utc).date().isoformat(),repositories=len(repos),forks=sum(r['fork'] for r in repos),languages=dict(Counter(r['language'] for r in repos if r['language'])))
def render(data):
    Path('assets/repositories.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    s='<rect width="850" height="210" rx="16" fill="#111c31"/>'
    s+=label(24,36,'REPOSITÓRIOS PÚBLICOS',16,'#b2c7e9',600,True)+label(24,98,str(data['repositories']),54,'#edf5ff',700)
    s+=label(24,131,str(data['forks'])+' forks incluídos',16,'#b6cee4')+label(24,175,data['through'],14,'#aba5d7',500,True)
    top=sorted(data['languages'].items(),key=lambda p:(-p[1],p[0]))[:4]
    for i,(lang,count) in enumerate(top):
        y=45+i*39
        w=280*count/max(1,top[0][1])
        s+=label(304,y,lang,17,'#f4f6ff',600)+f'<rect x="475" y="{y-12}" width="280" height="10" rx="5" fill="#2b3752"/><rect x="475" y="{y-12}" width="{w}" height="10" rx="5" fill="{["#88e3d9","#83cfed","#a1acf8","#b99de6"][i]}"/>'+label(788,y,str(count),16,'#f0f1ff',700,True)
    write('languages.svg',doc(850,210,'Repositórios públicos e suas quatro linguagens principais mais frequentes',s))
if __name__=='__main__':render(fetch(os.environ['GITHUB_REPOSITORY_OWNER']))
