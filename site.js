'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const root = document.documentElement;
const english = () => root.dataset.language === 'en';
const say = (pt, en) => english() ? en : pt;
const scheme = matchMedia('(prefers-color-scheme: dark)');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
let projectData = [];
let activity;
let repositories;
let currentProject;
let currentStep = 0;
let lastCommand = '';
let paused = reduce.matches;
function motionLabel() {
  $('#motion').textContent = paused ? say('Animar', 'Animate') : say('Pausar', 'Pause');
  $('#motion').setAttribute('aria-pressed', String(!paused));
}
function syncTheme() {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : scheme.matches;
  $('#snake-source').media = dark ? 'all' : 'not all';
  $('#theme').textContent = dark ? say('☼ Claro', '☼ Light') : say('◐ Escuro', '◐ Dark');
}
$('#theme').onclick = () => {
  root.dataset.theme = (root.dataset.theme ? root.dataset.theme === 'dark' : scheme.matches) ? 'light' : 'dark';
  syncTheme();
};
scheme.addEventListener('change', syncTheme);
syncTheme();
function numbers() {
  if(repositories){const top=Object.entries(repositories.languages).sort((a,b)=>b[1]-a[1]).slice(0,4).map(([name,n])=>name+' ('+n+')').join(', ');$('#repo-summary').textContent=repositories.repositories+say(' repositórios públicos, incluindo ',' public repositories, including ')+repositories.forks+' forks · '+top;}
  if (!activity) return;
  $('#numbers').textContent = say(
    activity.total+' contribuições em '+activity.activeDays+' dias ativos · '+activity.from+' a '+activity.through,
    activity.total+' contributions across '+activity.activeDays+' active days · '+activity.from+' to '+activity.through);
}
$('#lang').onclick = () => {
  root.dataset.language = english() ? 'pt' : 'en';
  root.lang = english() ? 'en' : 'pt-BR';
  motionLabel(); syncTheme(); numbers();
  if (lastCommand) run(lastCommand);
};
for (const filter of all('.filter')) filter.onclick = () => {
  for (const b of all('.filter')) b.setAttribute('aria-pressed',String(b===filter));
  for (const card of all('.card')) card.hidden = filter.dataset.filter !== 'all' && card.dataset.group !== filter.dataset.filter;
};
const dataReady = fetch('assets/projects.json').then(response => {
  if (!response.ok) throw Error('Project data unavailable');
  return response.json();
}).then(rows => {projectData=rows;}).catch(() => {});
fetch('assets/repositories.json').then(r=>r.ok?r.json():null).then(r=>{repositories=r;numbers();}).catch(()=>{});
fetch('assets/activity.json').then(response => response.ok ? response.json() : null).then(data=>{activity=data;numbers();}).catch(()=>{});
function svgElement(tag, attributes) {
  const node = document.createElementNS('http://www.w3.org/2000/svg',tag);
  for (const [key,value] of Object.entries(attributes)) node.setAttribute(key,value);
  return node;
}
function stage(index) {
  currentStep = index;
  const art = $('#walk-art svg');
  Array.from(art.querySelectorAll('.node')).forEach((node,i)=>node.classList.toggle('selected',i===index));
  Array.from($('#steps').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  $('#explain').textContent = (index+1)+' / '+currentProject.nodes.length+' — '+(english()?currentProject.stepsEn:currentProject.stepsPt)[index];
}
function showProject(p) {
  currentProject = p;
  $('#walk-title').textContent=english()?p.en:p.pt;
  const art=svgElement('svg',{viewBox:'0 0 510 224',role:'img','aria-label':say('Diagrama de arquitetura','Architecture diagram')});
  art.append(svgElement('rect',{width:510,height:224,fill:'#10182b'}));
  for(const [from,to] of p.edges){
    const [x,y]=p.pos[from], [u,v]=p.pos[to], m=(x+u)/2;
    const d='M'+x+' '+y+'C'+m+' '+y+' '+m+' '+v+' '+u+' '+v;
    art.append(svgElement('path',{d,class:'flow-line'}),svgElement('path',{d,class:'flow-line packet'}));
  }
  const buttons=[];
  p.nodes.forEach((node,i)=>{
    const n=(english() && p.id==='refactor') ? ['Source file','Python CLI','Gemini','Copy'][i] : node;
    const [x,y]=p.pos[i], w=Math.max(58,n.length*7.5+18);
    const g=svgElement('g',{class:'node'});
    const t=svgElement('text',{x,y:y+4,class:'flow-label'});t.textContent=n;
    g.append(svgElement('rect',{x:x-w/2,y:y-14,width:w,height:28,rx:8,class:'flow-block'}),t);art.append(g);
    const b=document.createElement('button');b.type='button';b.textContent=n;b.onclick=()=>stage(i);buttons.push(b);
  });
  $('#walk-art').replaceChildren(art);$('#steps').replaceChildren(...buttons);stage(0);
  $('#walk').showModal();$('#close').focus();
}
for (const b of all('.demo')) b.onclick=async()=>{
  await dataReady;
  const p=projectData.find(p=>p.id===b.dataset.project);
  if (p) showProject(p);
  else {$('#walk-title').textContent=say('Diagrama','Diagram');const img=document.createElement('img');img.src='assets/'+b.dataset.project+'.svg';img.width=400;img.alt=b.closest('.card').querySelector('h3').innerText;$('#walk-art').replaceChildren(img);$('#steps').replaceChildren();$('#explain').textContent='';$('#walk').showModal();}
};
$('#close').onclick=()=>$('#walk').close();
function run(raw) {
  lastCommand=raw;
  const cmd=raw.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
  let answer;
  if (/^(clear|limpar)$/.test(cmd)) {lastCommand='';answer='';}
  else if (/project|projeto/.test(cmd)) answer=say('Explore os fluxos de cinco projetos na galeria. ','Explore five projects in the gallery. ')+all('.card h3').map(n=>n.innerText).join(' · ');
  else if (/python|celery|django/.test(cmd)) answer=say('Usei Python no produtor de transações simuladas, na CLI de refatoração e na integração de dados com Django REST, Celery e Redis.','I used Python in the simulated transaction producer, the refactoring CLI, and data integration with Django REST, Celery and Redis.');
  else if (/yolo|tcc|pesquisa|research|visao|vision/.test(cmd)) answer=say('No TCC do IESB, nossa equipe avaliou o YOLOv8m para detectar EPIs. O artigo reporta mAP@50 de 0,76 e recall de 91,2% para capacetes.','For our IESB capstone we evaluated YOLOv8m for PPE detection. Our study reports 0.76 mAP@50 and 91.2% recall for hard hats.');
  else if (/\b(ai|ia|rag|llm|gemini)\b/.test(cmd)) answer=say('Trabalhei com busca de documentos por embeddings e LangChain.js, refatoração com Gemini e visão computacional com YOLOv8m.','I worked on document retrieval with embeddings and LangChain.js, refactoring with Gemini, and computer vision with YOLOv8m.');
  else if (/ssp|dados|data|\bbi\b/.test(cmd)) answer=say('Na SSP/DF, uso SQL, Python e Power BI para pesquisa de mercado e relatórios gerenciais. No painel público, dados simulados passam pelo RabbitMQ antes de chegar ao React.','At SSP/DF I use SQL, Python and Power BI for market research and management reporting. In my public dashboard simulated data crosses RabbitMQ before reaching React.');
  else if (/skill|tecnologia|competencia/.test(cmd)) answer=all('.skills article p').map(n=>n.textContent).join('\n');
  else if (/about|whoami|experiencia|experience|trajetoria|sobre/.test(cmd)) answer=say('Sou Vinícius Cordeiro Ribeiro, desenvolvedor full stack e analista de dados. Minha experiência inclui a SSP/DF, uma plataforma social e um sistema de gestão financeira em produção.','I’m Vinícius Cordeiro Ribeiro, a full-stack developer and data analyst. My experience includes SSP/DF and production social and financial platforms.');
  else if (/contact|contato|vaga|remote/.test(cmd)) answer=say('Disponível para remoto e para híbrido ou presencial em Brasília. Contato pelo LinkedIn ou pelo e-mail no rodapé.','Available for remote roles and for hybrid or on-site work in Brasília. Contact me through LinkedIn or the email in the footer.');
  else answer=say('Comandos: help, about, projects, skills, contact, clear. Também respondo sobre Python, RAG, TCC e dados com base neste portfólio.','Commands: help, about, projects, skills, contact, clear. I can also answer questions about Python, RAG, research and data from this portfolio.');
  $('#answer').textContent=answer;
}
$('#command').onsubmit=e=>{e.preventDefault();run($('#input').value);$('#input').value='';};
for (const b of all('[data-cmd]')) b.onclick=()=>run(b.dataset.cmd);
// Orthographic 3D projection. The range input provides keyboard and touch control.
const canvas=$('#network'), ctx=canvas.getContext('2d');
let angle=Number($('#rotation').value)*Math.PI/180;
let onScreen=true, frame=0,last=0;
function project(lat,lon){
  const v=Math.cos(lat),x=v*Math.cos(lon+angle),y=Math.sin(lat),z=v*Math.sin(lon+angle);
  return [250+181*(x*.91-y*.416),220+181*(x*.416+y*.91),z];
}
function draw(){
  if(!ctx)return;
  ctx.clearRect(0,0,500,450);
  for(let i=0;i<12;i++) for(let j=0;j<25;j++){
    const lat=-1.36+i*.23,lon=j*Math.PI*2/25+.31*Math.sin(lat*2.3),[x,y,z]=project(lat,lon);
    if(z < -.23) continue;
    const hue=x<245?'104,229,230':'171,151,255';
    ctx.strokeStyle='rgba('+hue+','+(.17+.58*Math.max(0,z))+')';ctx.lineWidth=1;
    const nextLat=lat+.23;
    for(const [u,v] of [project(lat,lon+2*Math.PI/25),project(nextLat,j*2*Math.PI/25+.31*Math.sin(nextLat*2.3)),...((i+j)%2===0?[project(nextLat,(j+1)*2*Math.PI/25+.31*Math.sin(nextLat*2.3))]:[])]){
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();
    }
    if((i*3+j)%7===0){ctx.fillStyle='#b9fffa';ctx.beginPath();ctx.arc(x,y,1+1.8*Math.max(0,z),0,2*Math.PI);ctx.fill();}
  }
  ctx.save();ctx.translate(250,220);ctx.rotate(-.39);ctx.strokeStyle='#667fac';ctx.beginPath();ctx.ellipse(0,0,231,54,0,0,2*Math.PI);ctx.stroke();ctx.restore();
}
function tick(now){
  frame=0;
  if(paused||!onScreen||document.hidden)return;
  if(now-last>50){angle+=Math.min(100,now-last)*.00009;last=now;draw();}
  frame=requestAnimationFrame(tick);
}
function schedule(){if(frame)cancelAnimationFrame(frame);frame=0;last=performance.now();if(!paused&&onScreen&&!document.hidden)frame=requestAnimationFrame(tick);}
$('#rotation').oninput=e=>{paused=true;angle=Number(e.target.value)*Math.PI/180;draw();motionLabel();schedule();};
$('#motion').onclick=()=>{paused=!paused;motionLabel();schedule();};
reduce.addEventListener('change',()=>{paused=reduce.matches;motionLabel();schedule();});
document.addEventListener('visibilitychange',schedule);
if(ctx){draw();canvas.parentElement.classList.add('live');new IntersectionObserver(entries=>{onScreen=entries[0].isIntersecting;schedule();}).observe(canvas);}
motionLabel();

const entry = new URLSearchParams(location.search);
if (entry.get('lang') === 'en' && !english()) $('#lang').click();
const initialProject = root.dataset.startProject || entry.get('project');
if (initialProject) dataReady.then(() => {
  const requested = projectData.find(project => project.id === initialProject);
  if (requested) showProject(requested);
});
