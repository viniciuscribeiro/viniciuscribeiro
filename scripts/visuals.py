"""Original vector artwork. Run from the repository root."""
from pathlib import Path
from math import sin, cos, pi
from html import escape
import json
A = Path('assets')
FONT = 'Inter,Segoe UI,Arial,sans-serif'
MONO = 'ui-monospace,Consolas,monospace'
def label(x,y,t,size,fill,weight=400,mono=False,extra=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="{MONO if mono else FONT}" font-size="{size}" font-weight="{weight}" {extra}>{escape(t)}</text>'
def doc(w,h,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title>{body}</svg>'
def write(name,content): (A/name).write_text(content+'\n')
style = """<style>.signal{stroke-dasharray:6 90;animation:flow 8s linear infinite}.beacon{animation:pulse 4s ease-in-out infinite alternate}@keyframes flow{to{stroke-dashoffset:-192}}@keyframes pulse{to{opacity:.35}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"""
def globe():
    # Project a twisted grid onto a sphere then rotate its axis in screen space.
    def point(i,j):
        lat=-1.31+i*2.62/10
        lng=j*2*pi/22 + .34*sin(2.4*lat)+.24
        x,y,z=cos(lat)*cos(lng),sin(lat),cos(lat)*sin(lng)
        return (round(250+184*(x*.91-y*.416),1),round(226+184*(x*.416+y*.91),1),z)
    s='<defs><radialGradient id="a"><stop stop-color="#5268fb" stop-opacity=".27"/><stop offset="1" stop-color="#5743cd" stop-opacity="0"/></radialGradient></defs><ellipse cx="252" cy="225" rx="245" ry="223" fill="url(#a)"/>'
    for i in range(10):
        for j in range(22):
            x,y,z=point(i,j)
            if z < -.18: continue
            for k,l in [(i,j+1),(i+1,j)]+([(i+1,j+1)] if (i+j)%2==0 else []):
                u,v,_=point(k,l);c='#67dfea' if x<245 else '#ad99ff'
                s+=f'<path d="M{x} {y}L{u} {v}" stroke="{c}" fill="none" opacity="{.14+.62*max(0,z):.2f}"/>'
            if (i*3+j)%5==0:s+=f'<circle class="beacon" cx="{x}" cy="{y}" r="{1+2.4*max(0,z):.1f}" fill="#bdfcff"/>'
    s+='<g fill="none" transform="rotate(-24 250 225)"><ellipse cx="250" cy="225" rx="235" ry="53" stroke="#788cef" opacity=".46"/><ellipse class="signal" cx="250" cy="225" rx="235" ry="53" stroke="#a0fffe" stroke-width="2"/></g>'
    return s
def art():
    write('orbital.svg',doc(500,450,'Malha neural com pulsos de dados',style+globe()))
    for dark,name in [(True,'capa-escuro.svg'),(False,'capa-claro.svg')]:
        bg,fg,mut=('#0b1123','#f2f5ff','#98b5e5') if dark else ('#edf2ff','#13234b','#35507c')
        body=style+f'<rect width="1200" height="310" rx="18" fill="{bg}"/><path d="M40 59H620M40 252H674" stroke="{mut}" opacity=".33"/>'
        body+=label(42,43,'VCR   /   ENGENHARIA DE SOFTWARE',17,mut,600,True)
        body+=label(37,148,'Vinícius Ribeiro',72,fg,700)+label(42,199,'Software, dados e inteligência artificial',26,fg)+label(42,281,'VALPARAÍSO DE GOIÁS  /  BRASIL',15,mut,500,True)
        # The dark field behind the globe preserves line contrast on both covers.
        body+='<path d="M792 0H1182Q1200 0 1200 18V292Q1200 310 1182 310H716Z" fill="#101a37"/><g transform="translate(763 -39) scale(.88)">'+globe()+'</g>'
        write(name,doc(1200,310,'Vinícius Ribeiro · Software, dados e inteligência artificial',body))
    term='<rect width="1000" height="126" rx="12" fill="#101a2a"/><circle cx="25" cy="22" r="4" fill="#78e5fa"/><circle cx="40" cy="22" r="4" fill="#8399ff"/><circle cx="55" cy="22" r="4" fill="#bc96ff"/>'
    term+=label(24,62,'vinicius@portfolio  ~  $ whoami',19,'#99b3cf',400,True)
    for n,t in enumerate(['Desenvolvedor full stack','Analista de dados','IA aplicada a documentos e imagens']):
        term+=f'<g class="t t{n}">'+label(24,104,'› '+t,24,'#9af1ef',600,True).replace('</text>', '<tspan class="cursor"> ▍</tspan></text>')+'</g>'
    term+='<style>.cursor{animation:blink 1.1s steps(2,start) infinite}@keyframes blink{to{visibility:hidden}}.t{opacity:0;animation:reveal 12s infinite}.t1{animation-delay:4s}.t2{animation-delay:8s}@keyframes reveal{0%,30%{opacity:1}33%,100%{opacity:0}}@media(prefers-reduced-motion:reduce){.t,.cursor{animation:none}.t0{opacity:1}}</style>'
    write('terminal.svg',doc(1000,126,'Terminal • full stack, análise de dados e IA aplicada',term))
projects=[
 ('stream','Painel em tempo real','Real-time dashboard','Dados','Data','Python / RabbitMQ / MongoDB / React','Transações simuladas passam pela fila, são persistidas e chegam à tela por Socket.IO.','Simulated transactions cross a queue, are persisted and reach the screen over Socket.IO.','real-time-data-dashboard',['Python','RabbitMQ','Node.js','MongoDB','React'],['Gera uma transação simulada.','Retém o evento até o consumo.','Consome a fila e transmite pelo Socket.IO.','Armazena as transações.','Recebe eventos e atualiza o painel.'],['Generates a simulated transaction.','Queues the event for consumption.','Consumes the queue and emits via Socket.IO.','Persists transactions.','Receives events and refreshes the dashboard.']),
 ('refactor','Agente de refatoração','Refactoring CLI','IA','AI','Python / Gemini / CLI','Uma CLI propõe tipagem e documentação e grava a resposta em uma cópia para revisão.','A CLI requests type hints and documentation and writes a separate file for review.','agente-cli-refatoracao',['Arquivo','Python CLI','Gemini','Cópia'],['Lê o arquivo de entrada.','Monta as instruções de tipagem e documentação.','Propõe a refatoração.','Grava o resultado para revisão.'],['Reads the source file.','Builds the type and documentation instructions.','Proposes the refactor.','Writes the result for review.']),
 ('store','Tech Store','Tech Store','Infra','Infra','React / Node.js / FastAPI / Docker','Interface, API e recomendações têm imagens Docker próprias, publicadas por workflow.','The frontend, API and recommender have separate Docker images published by a workflow.','tech-store-devops',['React','Node.js','FastAPI','Docker'],['Apresenta a loja.','Atende as rotas da aplicação.','Oferece recomendações.','Empacota os três serviços em imagens independentes.'],['Renders the storefront.','Serves application routes.','Provides recommendations.','Packages the three services into independent images.']),
 ('orm','MiniORM','MiniORM','Dados','Data','TypeScript / SQLite','Siga uma chamada de User.where() do modelo até o driver do banco.','Follow a User.where() call from the model to the database driver.','mini-orm-typescript',['User.where()','Builder','SQLite'],['Recebe o filtro no modelo.','Constrói a consulta.','Executa a operação no banco.'],['Receives the filter on the model.','Builds the query.','Runs the database operation.']),
 ('mesh','Arquitetura distribuída','Distributed architecture','Infra','Infra','Flask / DNS / Redis / Docker','Instâncias Flask compartilham a sessão no Redis enquanto o DNS distribui os acessos.','Flask instances share a Redis session while DNS distributes requests.','arquitetura-distribuida-docker',['DNS','Flask A','Flask B','Redis'],['Distribui acessos entre instâncias.','Atende uma requisição.','Pode atender a próxima requisição.','Mantém a sessão compartilhada.'],['Distributes traffic across instances.','Handles a request.','Can handle the next request.','Keeps the shared session.'])]
# True relationships; arrows indicate communication or packaging, not elapsed time.
edges={'stream':[(0,1),(1,2),(2,3),(2,4)],'refactor':[(0,1),(1,2),(2,3)],'store':[(0,3),(1,3),(2,3)],'orm':[(0,1),(1,2)],'mesh':[(0,1),(0,2),(1,3),(2,3)]}
coordinates={'stream':[(56,112),(174,112),(298,112),(445,61),(445,159)],'refactor':[(57,130),(180,87),(318,130),(450,84)],'store':[(77,56),(77,114),(77,172),(390,114)],'orm':[(76,144),(250,75),(424,144)],'mesh':[(60,114),(245,61),(245,166),(435,114)]}
def diagram(p):
    key,title,_,_,_,tech,*_=p
    nodes=p[9];pos=coordinates[key]
    s=style+'<defs><pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#34415f"/></pattern></defs><rect width="510" height="224" fill="#10182b"/><rect width="510" height="224" fill="url(#dots)"/>'
    for i,j in edges[key]:
        x,y=pos[i];u,v=pos[j];mid=(x+u)/2
        d=f'M{x} {y}C{mid} {y} {mid} {v} {u} {v}'
        s+=f'<path d="{d}" fill="none" stroke="#537191" stroke-width="2"/><path class="signal" d="{d}" fill="none" stroke="#7ef6ef" stroke-width="3"/>'
    for n,(x,y) in enumerate(pos):
        w=max(56,len(nodes[n])*7.5+18);s+=f'<rect x="{x-w/2}" y="{y-14}" width="{w}" height="28" rx="8" fill="#172443" stroke="{["#69d6de","#a797ed"][n%2]}"/>'
        s+=label(x,y+4,nodes[n],12,'#eff5ff',500,True,'text-anchor="middle"')
    write(key+'.svg',doc(510,224,title+' · '+tech,s))
    cap='<rect width="510" height="326" rx="12" fill="#111c32"/><g transform="translate(0 0)">'+s+'</g>'+label(20,265,title,25,'#eef4ff',700)+label(20,298,tech,14,'#b9cced',500,True)
    write('card-'+key+'.svg',doc(510,326,title,cap))
if __name__=='__main__':
    art()
    for project in projects: diagram(project)
    Path('assets/projects.json').write_text(json.dumps([dict(zip(('id','pt','en','groupPt','groupEn','tech','descPt','descEn','repo','nodes','stepsPt','stepsEn'),p),pos=coordinates[p[0]],edges=edges[p[0]]) for p in projects],ensure_ascii=False,indent=1)+'\n')
