"""Render original contribution artwork from the public GitHub calendar."""
from collections import Counter
from datetime import date,timedelta
from pathlib import Path
from html import escape
import json, os, subprocess
from visuals import doc, label, write

def github_calendar(owner):
    query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}'
    out=subprocess.check_output(['gh','api','graphql','-f','query='+query,'-f','login='+owner],text=True)
    weeks=json.loads(out)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    return [(d['date'],d['contributionCount'],levels.index(d['contributionLevel'])) for w in weeks for d in w['contributionDays']]

def render(days):
    days=sorted(days)
    if not days or len(set(d[0] for d in days))!=len(days): raise ValueError('Expected a nonempty calendar with unique dates')
    first=date.fromisoformat(days[0][0]); origin=first-timedelta(days=(first.weekday()+1)%7)
    cells={};monthly=Counter()
    for iso,count,level in days:
        assert 0<=level<=4 and count>=0
        delta=(date.fromisoformat(iso)-origin).days
        cells[(delta//7,delta%7)]=(iso,count,level)
        monthly[iso[:7]]+=count
    total=sum(x[1] for x in days)
    # Visit the occupied days in calendar order and close the route for a seamless loop.
    targets=sorted(p for p,(_,n,_) in cells.items() if n)
    route=[(0,3)];hits={}
    for u,v in [*targets,(0,3)]:
        x,y=route[-1]
        for nx in range(x,u,1 if u>x else -1):route.append((nx+(1 if u>x else -1),y))
        for ny in range(y,v,1 if v>y else -1):route.append((u,ny+(1 if v>y else -1)))
    for n,p in enumerate(route):hits.setdefault(p,n)
    size=16
    def xy(p):return 35+p[0]*size,65+p[1]*size
    path='M'+' '.join('%d,%d'%xy(p) for p in route)
    length=max(1,len(route)-1);dur=max(12,length*.145)
    width=70+(max(p[0] for p in cells)+1)*size
    for theme in ['light','dark']:
        isdark=theme=='dark'
        bg,fg,mut,base=('#0d172b','#e1edff','#a3b7d7','#23314a') if isdark else ('#eef3ff','#182b4a','#425b7a','#d5dff0')
        colors=[base,'#5caaa9','#3cabb7','#587dd9','#9568d0']
        s=f'<defs><path id="route" d="{path}"/><filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2"/></filter></defs><rect width="{width}" height="218" rx="15" fill="{bg}"/>'
        s+=label(27,31,'ARCADE   /   CONTRIBUTIONS',15,fg,700,True)
        for p,(iso,n,lvl) in cells.items():
            x,y=xy(p);s+=f'<rect x="{x-5.5}" y="{y-5.5}" width="11" height="11" rx="3" fill="{colors[lvl]}"><title>{iso} · {n}</title></rect>'
        if targets:
            s+='<g class="moving">'
            for p in targets:
                x,y=xy(p);frac=hits[p]/length
                # A short pulse at first contact, synchronized to the moving head.
                moment=max(.002,min(.97,frac))
                finish=min(.997,moment+.55/dur)
                s+=f'<g><rect x="{x-5.5}" y="{y-5.5}" width="11" height="11" rx="3" fill="{base}" opacity="0"><animate attributeName="opacity" values="0;0;.9;.9;0" keyTimes="0;{moment:.5f};{finish:.5f};.999;1" dur="{dur:.3f}s" repeatCount="indefinite"/></rect><g opacity="0"><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{moment:.5f};{finish:.5f};1" calcMode="discrete" dur="{dur:.3f}s" repeatCount="indefinite"/><circle cx="{x}" cy="{y}" r="11" stroke="{fg}" fill="none"/><path d="M{x-15} {y}h5m20 0h5M{x} {y-15}v5m0 20v5" stroke="{colors[3]}"/></g></g>' 
            for i in range(11,-1,-1):
                opacity=round(1-i*.059,2);color=('#54e5dc' if isdark else '#006b80') if i<6 else '#8d7af1'
                ident='id="move"' if i==0 else ''
                anim=f'<animateMotion {ident} dur="{dur:.3f}s" begin="{-dur+i*.088:.3f}s" repeatCount="indefinite" rotate="auto"><mpath xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#route"/></animateMotion>'
                # Head and each articulated segment follow the same route with a short delay.
                shape=('<path d="M-7 -6L2 -7L9 -3L10 2L3 7L-7 6Z" fill="'+color+'" stroke="'+fg+'"/><circle cx="4" cy="-3" r="1.6" fill="#111b3e"/><circle cx="4" cy="3" r="1.6" fill="#111b3e"/>') if not i else f'<rect x="-5" y="{-max(2,6-i*.3):.1f}" width="10" height="{max(4,12-i*.6):.1f}" rx="4" fill="{color}"/><path d="M-2 -3L1 0L-2 3" fill="none" stroke="{bg}"/>'
                s+=f'<g opacity="{opacity}">{anim}<ellipse rx="8" ry="6" fill="{color}" opacity=".6" filter="url(#glow)"/>{shape}</g>'
            s+='</g>'
        s+=label(27,194,f'{days[0][0]} — {days[-1][0]}   /   {total} contrib.',14,mut,500,True)
        s+='<style>@media(prefers-reduced-motion:reduce){.moving{display:none}}</style>'
        write('snake-'+theme+'.svg',doc(width,218,'Calendário público de contribuições · '+str(total),s))
    info={'from':days[0][0],'through':days[-1][0],'total':total,'activeDays':len(targets),'months':dict(sorted(monthly.items()))}
    Path('assets/activity.json').write_text(json.dumps(info,indent=2)+'\n')
    s='<rect width="850" height="174" rx="16" fill="#121a30"/>'
    s+=label(25,37,'GITHUB   /   ATIVIDADE MENSAL',16,'#adbee2',600,True)+label(25,87,str(total),42,'#f3f7ff',700)+label(25,118,'contribuições',17,'#c1d1ee')
    for i,(m,n) in enumerate(sorted(monthly.items())):
        x=238+i*44;h=80*n/max(1,max(monthly.values()))
        s+=f'<rect x="{x}" y="{119-h}" width="23" height="{max(1,h)}" rx="2" fill="#83e9e4"/>'+label(x+11,143,m[5:],12,'#bfcee6',500,True,'text-anchor="middle"')+label(x+11,112-h,str(n),11,'#dedaf9',500,True,'text-anchor="middle"')
    write('activity.svg',doc(850,174,'Contribuições mensais de '+days[0][0]+' a '+days[-1][0],s))
if __name__=='__main__':render(github_calendar(os.environ.get('GITHUB_REPOSITORY_OWNER','viniciuscribeiro')))
