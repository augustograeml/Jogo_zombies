/* Conversão dos modelos analisados para elementos nativos do StarUML 7.
 * Executar dentro de uma extensão do StarUML, com app/type disponíveis.
 * Não modifica o código C++ nem incorpora imagens aos diagramas editáveis.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = __dirname;
const OUTPUT = path.join(ROOT, 'zombies-projeto.mdj');
const input = JSON.parse(fs.readFileSync(path.join(ROOT, 'modelo-uml.json'), 'utf8'));
const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, 'diagramas.json'), 'utf8'));
const colors = { Gerenciadores:'#E3EBF4', Entidades:'#E9F2E8', Estados:'#F3EDDB',
  Observers:'#F4E7E7', Listas:'#E4F1EE', Logica:'#E8E8F6', Persistencia:'#F0E9F5',
  Audio:'#F6EAD9', Animacao:'#EBF3DE', Interface:'#E1EFF6', Recursos:'#F1EFE7', Fisica:'#F2E4E8' };
const patterns = { 'Gerenciadores::Gerenciador_Grafico':'Singleton',
  'Gerenciadores::Gerenciador_Estados':'Singleton, State context',
  'Gerenciadores::Gerenciador_Eventos':'Singleton', 'Persistencia::Slots':'Singleton',
  'Audio::Efeitos':'Singleton, Observer', 'Logica::Eventos':'Subject',
  'Logica::Observador':'Observer', 'Logica::Pontuacao':'Observer', 'Audio::ObservadorSom':'Observer',
  'Persistencia::CriterioResultado':'Strategy', 'Persistencia::CriterioPontos':'Strategy',
  'Persistencia::CriterioTempo':'Strategy', 'Listas::Lista::Iterador':'Iterator', 'Estados::Estado':'State' };
const visibility = { '+':'public', '-':'private', '#':'protected' };
const unescape = s => (s || '').replace(/\\n/g, '\n');
const caption = s => unescape(s).replace(/\n+/g, ' / ');
const alias = s => s.replace(/\W+/g, '_');
const models = new Map();
const structuralRelations = [];
const nativeDiagrams = [];
let project, structure, behavior;

function attach(parent, field, model) {
  model._parent = parent;
  parent[field].push(model);
  return model;
}
function model(kind, parent, field='ownedElements', name='') {
  if (!type[kind]) throw new Error('Tipo StarUML inexistente: '+kind);
  const m = new type[kind](); m.name = caption(name);
  return attach(parent, field, m);
}
function style(view, size=12) {
  view.font.face = 'DejaVu Sans'; view.font.size = size;
  view.lineColor = '#526278'; view.showShadow = false;
  view.traverse(v => { if (v.font) { v.font.face='DejaVu Sans'; v.font.size=size; } });
}
function node(kind, diagram, m, box, fill='#E8EEF6') {
  if (!type[kind]) throw new Error('Vista StarUML inexistente: '+kind);
  const v = new type[kind](); v.model = m;
  v.initialize(null, box.x, box.y, box.x+box.width, box.y+box.height);
  style(v); v.fillColor = fill;
  diagram.addOwnedView(v);
  return v;
}
function edge(kind, diagram, m, tail, head, route) {
  const v = new type[kind](); v.model=m; v.tail=tail; v.head=head;
  v.initialize(null, tail.getCenter().x, tail.getCenter().y, head.getCenter().x, head.getCenter().y);
  style(v, 11); v.showVisibility=false; v.showProperty=false;
  v.lineStyle=type.EdgeView.LS_OBLIQUE;
  if (route && route.length > 1) {
    v.points.clear(); route.forEach(p=>v.points.add(new type.Point(p.x,p.y)));
  }
  diagram.addOwnedView(v);
  return v;
}
function diagram(kind, parent, d) {
  const m = model(kind,parent,'ownedElements',d.id+' | '+d.title);
  m.documentation = d.description+'\n\nFonte: plantuml/'+d.id+'.puml';
  nativeDiagrams.push(m);
  return m;
}
function note(diagram, text, box) {
  const v = node('UMLNoteView',diagram,null,box,'#FFF6D9');
  v.text=unescape(text); v.wordWrap=true;
  return v;
}
function svgKey(g) {
  // Chave que o .puml usa para o elemento (alias apos "as"). PlantUML 1.2026 grava
  // data-qualified-name="<pacote>.<alias>" e referencia as arestas pelo id do grupo
  // (entNNNN); versoes antigas gravavam data-entity="<alias>". Os dois formatos sao lidos.
  const legacy=g.getAttribute('data-entity'); if (legacy) return legacy;
  const q=g.getAttribute('data-qualified-name'); if (!q) return null;
  const cls=(g.getAttribute('class')||'').split(/\s+/);
  if (cls.includes('cluster')) return q;
  if (cls.includes('start_entity')) return q.slice(q.lastIndexOf('.start.'));
  if (cls.includes('end_entity')) return q.slice(q.lastIndexOf('.end.'));
  return q.slice(q.lastIndexOf('.')+1);
}
function geometry(d, scale=1.35) {
  const xml = new DOMParser().parseFromString(fs.readFileSync(path.join(ROOT,'svg',d.id+'.svg'),'utf8'),'image/svg+xml');
  const svg = document.importNode(xml.documentElement,true);
  const host = document.createElement('div'); host.style.cssText='position:absolute;left:-100000px;top:0;visibility:hidden;';
  host.appendChild(svg); document.body.appendChild(host);
  const entities = new Map(), links = new Map(), notes=[], keys = new Map();
  const namedNotes=new Set(source(d).map(l=>l.trim().match(/^note as (\w+)/)?.[1]).filter(Boolean));
  for (const g of svg.querySelectorAll('g')) {
    const a=svgKey(g), id=g.id;
    if (a || (id && !id.startsWith('link_'))) {
      const b=g.getBBox();
      const box={x:b.x*scale+80,y:b.y*scale+80,width:b.width*scale,height:b.height*scale};
      if (a) entities.set(a,box);
      if (id) entities.set(id,box);
      if (a && id) keys.set(id,a);
      if (a && (/^GMN\d+$/.test(a)||namedNotes.has(a))) notes.push({text:[...g.querySelectorAll('text')].map(t=>t.textContent).join('\n'),box});
    }
  }
  let order=0;
  for (const g of svg.querySelectorAll('g')) {
    let source=g.getAttribute('data-entity-1'), target=g.getAttribute('data-entity-2');
    if (!source || !target) continue;
    source=keys.get(source)||source; target=keys.get(target)||target;
    const p=g.querySelector('path');
    if (!p) continue;
    const len=p.getTotalLength(), points=[];
    for (let k=0;k<=Math.max(2,Math.ceil(len/40));k++) {
      const pt=p.getPointAtLength(len*k/Math.max(2,Math.ceil(len/40)));
      points.push({x:pt.x*scale+80,y:pt.y*scale+80});
    }
    const key=source+'|'+target, line=Number(g.getAttribute('data-source-line'));
    if (!links.has(key)) links.set(key,[]);
    // Sem data-source-line (formato atual), a ordem do documento decide entre rotas do mesmo par.
    links.get(key).push({line:Number.isFinite(line)?line:order++,points});
  }
  links.forEach(v=>v.sort((a,b)=>a.line-b.line));
  host.remove();
  return {entities,links,notes,route(a,b){const v=links.get(a+'|'+b);return v?.shift()?.points;}};
}
function owner(qname) {
  const parts=qname.split('::'); parts.pop(); let p=structure, prefix='';
  for (const part of parts) {
    prefix=prefix ? prefix+'::'+part : part;
    if (!models.has(prefix)) models.set(prefix,model('UMLPackage',p,'ownedElements',part));
    p=models.get(prefix);
  }
  return p;
}
function parameter(raw) {
  // Types without parameter names remain anonymous; pointers/references and arrays retain their spelling.
  const text=raw.trim();
  const found=text.match(/(?:\s+|(?<=[*&]))([A-Za-z_]\w*)(\s*\[[^\]]*\])?$/);
  if (found && !['const','void','int','long','short','float','double','bool','unsigned','signed'].includes(found[1])) {
    return {name:found[1],type:text.slice(0,found.index).trim()+(found[2]||'')};
  }
  return {name:'',type:text};
}
function createTypes() {
  for (const [q,c] of Object.entries(input.types).sort((a,b)=>a[0].split('::').length-b[0].split('::').length)) {
    const m=model(c.kind==='enum'?'UMLEnumeration':'UMLClass',owner(q),'ownedElements',c.name);
    models.set(q,m); m.isAbstract=Boolean(c.abstract);
    m.stereotype=c.local?'local':c.kind==='struct'?'struct':c.kind==='module'?'module':patterns[q]||'';
    if (['Estados::Menu::Botao','Estados::Menus::Textbox','Observers::Observer_Tecla'].includes(q)) m.stereotype='legado';
    m.documentation=`C++: ${q}\nFonte: ${c.source}:${c.line}\nTipo: ${c.kind}\n${c.template?'Template: '+c.template+'\n':''}`+
      (c.friends.length?'Friend: '+c.friends.join(', ')+'\n':'')+(c.kind==='module'?'Agrupamento UML de funções livres; não é uma classe C++.':'');
    for (const name of c.template.replace(/[<>]/g,'').split(',').map(s=>s.trim()).filter(Boolean))
      model('UMLTemplateParameter',m,'templateParameters',name);
    for (const f of c.fields) {
      const a=model('UMLAttribute',m,'attributes',f.name);
      Object.assign(a,{type:f.type,visibility:visibility[f.access],isStatic:!!f.static,documentation:`${c.source}:${f.line}`});
    }
    for (const f of c.methods) {
      const o=model('UMLOperation',m,'operations',f.name);
      Object.assign(o,{visibility:visibility[f.access],isStatic:!!f.static,isAbstract:!!f.abstract,
        isQuery:f.tail.includes('const'),documentation:`${c.source}:${f.line}\nAssinatura C++: ${f.signature}\nQualificadores: ${f.tail.trim()}`});
      for (const raw of f.parameters) {
        const p=model('UMLParameter',o,'parameters'); Object.assign(p,parameter(raw));
        p.documentation='C++: '+raw;
      }
      if (f.return) {
        const p=model('UMLParameter',o,'parameters'); p.direction='return'; p.type=f.return;
      }
    }
    for (const value of c.values) model('UMLEnumerationLiteral',m,'literals',value);
  }
  for (const r of input.relations) {
    const a=models.get(r.a), b=models.get(r.b);
    let m;
    if (r.kind==='inheritance') { m=model('UMLGeneralization',a); m.source=a; m.target=b; }
    else if (r.kind==='dependency') { m=model('UMLDependency',a,'ownedElements',r.label); m.source=a; m.target=b; }
    else {
      m=model('UMLAssociation',a,'ownedElements',r.label);
      m.end1.reference=a; m.end2.reference=b; m.end2.multiplicity=r.multiplicity;
      if (r.kind==='composition') m.end1.aggregation='composite';
      else m.end2.navigable='navigable';
    }
    m.documentation='Evidência: '+r.evidence;
    structuralRelations.push({r,m});
  }
}
function createClasses(d) {
  const dg=diagram('UMLClassDiagram',structure,d), geo=geometry(d), views=new Map();
  for (const q of d.types) {
    const c=input.types[q], box=geo.entities.get(alias(q));
    // Older packaged SVGs can lack a view for a newly introduced nested type.
    // Keep the current model and skip only that visual node so conversion remains usable.
    if (!box || !c) continue;
    const v=node(c.kind==='enum'?'UMLEnumerationView':'UMLClassView',dg,models.get(q),box,colors[q.split('::')[0]]||'#E5E9EF');
    v.showNamespace=true; v.showProperty=false; v.showType=true; v.showVisibility=true;
    if (d.id.startsWith('01-')) { v.suppressAttributes=true;v.suppressOperations=true;v.suppressLiterals=true; }
    views.set(q,v);
  }
  for (const {r,m} of structuralRelations) {
    if (!views.has(r.a)||!views.has(r.b)||(d.id.startsWith('01-')&&r.kind==='dependency')) continue;
    const v=edge(m instanceof type.UMLGeneralization?'UMLGeneralizationView':m instanceof type.UMLDependency?'UMLDependencyView':'UMLAssociationView',
      dg,m,views.get(r.a),views.get(r.b),geo.route(alias(r.a),alias(r.b)));
    if (d.id.startsWith('01-')) { v.showMultiplicity=false; v.showProperty=false; }
  }
  geo.notes.forEach(n=>note(dg,n.text,n.box));
}
function source(d) { return fs.readFileSync(path.join(ROOT,'plantuml',d.id+'.puml'),'utf8').split('\n'); }
function visibleNotes(dg,geo) { geo.notes.forEach(n=>note(dg,n.text,n.box)); }
function createComponentsOrUseCases(d) {
  const pack=model('UMLPackage',behavior,'ownedElements',d.id), use=d.kind==='casos de uso';
  const dg=diagram(use?'UMLUseCaseDiagram':'UMLComponentDiagram',pack,d),geo=geometry(d,1.5),views=new Map();
  const lines=source(d), subject=use?model('UMLUseCaseSubject',pack,'ownedElements','Zombies++'):null;
  if (subject) {
    const box=geo.entities.get('Zombies..');
    if (box) { const sv=node('UMLUseCaseSubjectView',dg,subject,box,'#FFFFFF');sv.zIndex=-1; }
  }
  for (const l of lines) {
    const decl=l.trim().match(/^(component|artifact|folder|actor|usecase)\s+"([^"]+)"\s+as\s+(\w+)(?:\s+<<([^>]+)>>)?/);
    if (!decl) continue;
    const [_,kind,text,key,st]=decl;
    const mk={component:'UMLComponent',artifact:'UMLArtifact',folder:'UMLPackage',actor:'UMLActor',usecase:'UMLUseCase'}[kind];
    const vk={component:'UMLComponentView',artifact:'UMLArtifactView',folder:'UMLPackageView',actor:'UMLActorView',usecase:'UMLUseCaseView'}[kind];
    const m=model(mk,kind==='usecase'?subject:pack,'ownedElements',unescape(text)); m.stereotype=st||'';
    const v=node(vk,dg,m,geo.entities.get(key)||{x:80,y:80,width:240,height:90});
    v.showProperty=false; v.suppressAttributes=true;v.suppressOperations=true; views.set(key,v);
  }
  for (const l of lines) {
    const match=l.trim().match(/^(\w+)\s+(\.\.>|-->)\s+(\w+)(?:\s*:\s*(.*))?$/);
    if (!match) continue;
    const [,a,arrow,b,label='']=match;
    const include=label.includes('<<include>>'),extend=label.includes('<<extend>>');
    const kind=include?'UMLInclude':extend?'UMLExtend':arrow==='..>'?'UMLDependency':'UMLAssociation';
    const m=model(kind,pack,'ownedElements',unescape(label.replace(/<<[^>]+>>\s*/,'')).trim());
    if (kind==='UMLAssociation') {m.end1.reference=views.get(a).model;m.end2.reference=views.get(b).model;}
    else { m.source=views.get(a).model; m.target=views.get(b).model; }
    edge(kind+'View',dg,m,views.get(a),views.get(b),geo.route(a,b));
  }
  visibleNotes(dg,geo);
}
function createStates(d) {
  const sm=model('UMLStateMachine',behavior,'ownedElements',d.id);
  const top=model('UMLRegion',sm,'regions','Região principal');
  const dg=diagram('UMLStatechartDiagram',sm,d),geo=geometry(d,1.6),views=new Map(),regions=new Map();
  const stack=[{region:top,key:''}];
  const transitions=[];
  for (const raw of source(d)) {
    const l=raw.trim();
    const decl=l.match(/^state\s+"([^"]+)"\s+as\s+(\w+)(\s*\{)?$/);
    if (decl) {
      const [,name,key,open]=decl, current=stack.at(-1);
      const m=model('UMLState',current.region,'vertices',unescape(name));
      const v=node('UMLStateView',dg,m,geo.entities.get(key)||{x:100,y:100,width:280,height:160});
      v.showProperty=false; views.set(key,v);
      if (current.view) {v.containerView=current.regionView;current.regionView.containedViews.push(v);}
      if (open) {
        const region=model('UMLRegion',m,'regions','');
        const rv=new type.UMLRegionView(); rv.model=region; style(rv);
        rv.height=Math.max(120,v.height-55); rv.width=v.width;
        v.decompositionCompartment.addSubView(rv);
        regions.set(key,region); stack.push({region,key,view:v,regionView:rv});
      }
      continue;
    }
    if (l==='}'&&stack.length>1) {stack.pop();continue;}
    const tr=l.match(/^(\[\*\]|\w+)\s+-->\s+(\[\*\]|\w+)(?:\s*:\s*(.*))?$/);
    if (tr) {transitions.push({a:tr[1],b:tr[2],label:unescape(tr[3]||''),scope:{...stack.at(-1)}});continue;}
    const internal=l.match(/^(\w+)\s*:\s*(.*)$/);
    if (internal&&views.has(internal[1])) {
      const state=views.get(internal[1]).model;
      if (!state.regions.length) model('UMLRegion',state,'regions','');
      const t=model('UMLTransition',state.regions[0],'transitions',unescape(internal[2]));
      t.kind='internal';t.source=state;t.target=state;
    }
  }
  function endpoint(key,other,scope,final=false) {
    if (key!=='[*]') return key;
    const id=(final?'.end.':'.start.')+scope.key;
    if (!views.has(id)) {
      const routes=geo.links.get(final?other+'|'+id:id+'|'+other);
      const points=routes?.[0]?.points;
      const p=points ? (final?points.at(-1):points[0]):{x:100,y:80};
      const m=model(final?'UMLFinalState':'UMLPseudostate',scope.region,'vertices','');
      const v=node(final?'UMLFinalStateView':'UMLPseudostateView',dg,m,{x:p.x-12,y:p.y-12,width:24,height:24});
      if (scope.regionView) {v.containerView=scope.regionView;scope.regionView.containedViews.push(v);}
      views.set(id,v);
    }
    return id;
  }
  for (const t of transitions) {
    const a=endpoint(t.a,t.b,t.scope),b=endpoint(t.b,t.a,t.scope,true);
    const m=model('UMLTransition',t.scope.region,'transitions',t.label);
    m.source=views.get(a).model;m.target=views.get(b).model;
    edge('UMLTransitionView',dg,m,views.get(a),views.get(b),geo.route(a,b));
  }
  visibleNotes(dg,geo);
}
function createSequence(d) {
  const collaboration=model('UMLCollaboration',behavior,'ownedElements',d.id);
  const interaction=model('UMLInteraction',collaboration,'ownedElements',d.title);
  const dg=diagram('UMLSequenceDiagram',interaction,d);dg.showSequenceNumber=false;
  const lines=source(d),participants=[],views=new Map(),stack=[],fragments=[];
  for (const raw of lines) {
    const l=raw.trim(),p=l.match(/^(participant|actor|database)\s+(?:"([^"]+)"\s+as\s+(\w+)|(\w+))$/);
    if (!p) continue;
    const [,kind,label,key0,single]=p,key=key0||single,name=unescape(label||single);
    const role=model('UMLAttribute',collaboration,'attributes',key);
    if (kind==='actor') role.type=model('UMLActor',collaboration,'ownedElements',name);
    else if (kind==='database') role.type=model('UMLArtifact',collaboration,'ownedElements',name);
    const life=model('UMLLifeline',interaction,'participants',name);life.represent=role;
    const v=node('UMLSeqLifelineView',dg,life,{x:180+participants.length*560,y:80,width:320,height:1200});
    v.showProperty=false;v.showType=false;v.linePart.model=life;
    if (kind==='actor') v.stereotypeDisplay=type.UMLGeneralNodeView.SD_ICON;
    views.set(key,v);participants.push(v);
  }
  let y=220;
  function addOperand(frame,guard) {
    const m=model('UMLInteractionOperand',frame.m,'operands','');m.guard=unescape(guard);
    const v=new type.UMLInteractionOperandView();v.model=m;v.height=80;style(v);
    frame.v.operandCompartment.addSubView(v);
    const item={m,v,start:y};frame.operands.push(item);frame.current=item;return item;
  }
  for (let index=0;index<lines.length;index++) {
    const l=lines[index].trim();
    const msg=l.match(/^(\w+)\s+(-->|->)\s+(\w+)\s*:\s*(.*)$/);
    if (msg) {
      const [,a,arrow,b,text]=msg,m=model('UMLMessage',interaction,'messages',unescape(text));
      m.source=views.get(a).model;m.target=views.get(b).model;m.messageSort=arrow==='-->'?'reply':'synchCall';
      const av=views.get(a).linePart,bv=views.get(b).linePart;
      const v=edge('UMLSeqMessageView',dg,m,av,bv);
      v.points.clear();const x1=views.get(a).getCenter().x,x2=views.get(b).getCenter().x;
      v.points.add(new type.Point(x1,y));
      if(a===b){v.points.add(new type.Point(x1+30,y));v.points.add(new type.Point(x1+30,y+20));v.points.add(new type.Point(x1,y+20));}
      else v.points.add(new type.Point(x2,y));
      v.showProperty=false;v.showType=false;
      y+=Math.max(86,unescape(text).split('\n').length*20+65);
      continue;
    }
    const start=l.match(/^(loop|alt|opt|group)\s+(.*)$/);
    if (start) {
      const [,kind,label]=start,parent=stack.length?stack.at(-1).current.m:interaction;
      const m=model('UMLCombinedFragment',parent,parent===interaction?'fragments':'ownedElements',unescape(label));
      m.interactionOperator=kind==='group'?'seq':kind;
      const depth=stack.length,x=participants[0].left-65+depth*18;
      const v=node('UMLCombinedFragmentView',dg,m,{x,y:y-25,width:participants.at(-1).getRight()-x+100-depth*18,height:100},'#FFFFFF');
      v.zIndex=0;const frame={m,v,start:y-25,operands:[]};fragments.push(frame);stack.push(frame);
      y+=45;addOperand(frame,kind==='group'?'':label);y+=25;continue;
    }
    const alternative=l.match(/^else(?:\s+(.*))?$/);
    if (alternative) {
      const frame=stack.at(-1);frame.current.v.height=y-frame.current.start;
      addOperand(frame,alternative[1]||'else');y+=65;continue;
    }
    if (l==='end') {
      const frame=stack.pop();if(!frame)throw new Error('Bloco de sequência sem início');
      frame.current.v.height=y-frame.current.start+20;
      frame.v.height=y-frame.start+30;y+=45;continue;
    }
    if (l.startsWith('note over ')) {
      const nm=l.match(/^note over ([\w,]+)(?:\s*:\s*(.*))?$/);if(!nm)continue;
      let text=nm[2]||'';
      if (nm[2]===undefined) {const acc=[];while(++index<lines.length&&lines[index].trim()!=='end note')acc.push(lines[index].trim());text=acc.join('\n');}
      const nv=nm[1].split(',').map(k=>views.get(k)),x=Math.min(...nv.map(v=>v.getCenter().x))-140;
      const width=Math.max(500,Math.max(...nv.map(v=>v.getCenter().x))-x+180),height=unescape(text).split('\n').length*21+25;
      note(dg,text,{x,y,width,height});y+=height+50;
    }
  }
  if (stack.length) throw new Error('Blocos de sequência não fechados: '+d.id);
  participants.forEach(v=>{v.height=y+80-v.top;v.linePart.height=y-v.top;});
}
function createActivity(d) {
  const act=model('UMLActivity',behavior,'ownedElements',d.id),dg=diagram('UMLActivityDiagram',act,d);
  const stack=[],groups=[],groupStack=[]; let pending=[],index=0;
  function flow(target,incoming=pending) {
    for (const {source,guard=''} of incoming) {
      const m=model('UMLControlFlow',act,'edges','');m.source=source.model;m.target=target.model;m.guard=guard;
      edge('UMLControlFlowView',dg,m,source,target);
    }
  }
  function make(kind,name,connect=true) {
    const m=model(kind,groupStack.at(-1)?.m||act,'nodes',unescape(name));
    const vk=kind==='UMLAction'?'UMLActionView':'UMLControlNodeView';
    const lines=unescape(name).split('\n'),width=kind==='UMLAction'?Math.max(350,Math.max(...lines.map(s=>s.length))*7+35):35;
    const v=node(vk,dg,m,{x:100,y:100+index++*100,width,height:kind==='UMLAction'?Math.max(55,lines.length*21+20):35});
    v.showProperty=false;v.wordWrap=true;
    if(connect)flow(v);pending=[{source:v}];
    return v;
  }
  let noteText='';
  for (const raw of source(d)) {
    const l=raw.trim();
    if (l==='start') {make('UMLInitialNode','',false);continue;}
    if (l==='stop') {make('UMLActivityFinalNode','');pending=[];continue;}
    const part=l.match(/^partition "([^"]+)" \{$/);
    if (part) {const m=model('UMLActivityPartition',act,'groups',part[1]);const g={m};groups.push(g);groupStack.push(g);continue;}
    if (l==='}'&&groupStack.length) {groupStack.pop();continue;}
    const test=l.match(/^if \((.*)\) then \((.*)\)$/);
    if (test) {
      make('UMLAction',test[1]);const dec=make('UMLDecisionNode','');
      stack.push({dec,trueGuard:test[2],falseGuard:'nao',hasElse:false});pending=[{source:dec,guard:test[2]}];continue;
    }
    const otherwise=l.match(/^else(?: \((.*)\))?$/);
    if (otherwise) {const s=stack.at(-1);s.yes=pending;s.hasElse=true;s.falseGuard=otherwise[1]||'nao';pending=[{source:s.dec,guard:s.falseGuard}];continue;}
    if (l==='endif') {
      const s=stack.pop(); const ins=s.hasElse?[...s.yes,...pending]:[...pending,{source:s.dec,guard:s.falseGuard}];
      if (ins.length>1) {const merge=make('UMLMergeNode','',false);flow(merge,ins);pending=[{source:merge}];}
      else pending=ins;
      continue;
    }
    if (l.startsWith(':')&&l.endsWith(';')) {make('UMLAction',l.slice(1,-1));continue;}
    if (l.startsWith('note right')) {noteText='';continue;}
    if (l==='end note') {dg.documentation+='\n\n'+noteText;dg._zombiesActivityNote=noteText;continue;}
    if (!l.startsWith('@')&&!l.startsWith('skinparam')&&!l.startsWith('title ')&&l)noteText+=l+'\n';
  }
  if (stack.length||groupStack.length)throw new Error('Atividade não fechada: '+d.id);
  dg._zombiesActivityGroups=groups;
}
function finishActivity(dg,canvas) {
  // Native layout reverses the relationship direction internally, so BT gives source -> target from top to bottom.
  dg.layout('BT',{node:180,edge:45,rank:120},type.EdgeView.LS_OBLIQUE);
  dg.arrangeDiagram(canvas);
  for (const g of dg._zombiesActivityGroups||[]) {
    const views=dg.ownedViews.filter(v=>g.m.nodes.includes(v.model));if(!views.length)continue;
    const x=Math.min(...views.map(v=>v.left))-60,y=Math.min(...views.map(v=>v.top))-70;
    const r=Math.max(...views.map(v=>v.getRight()))+60,b=Math.max(...views.map(v=>v.getBottom()))+55;
    const sv=node('UMLSwimlaneView',dg,g.m,{x,y,width:r-x,height:b-y},'#FFFFFF');
    sv.zIndex=-1;sv.isVertical=true;
    views.forEach(v=>{v.containerView=sv;sv.containedViews.push(v);});
  }
  if(dg._zombiesActivityNote){
    const bottom=Math.max(...dg.ownedViews.map(v=>v.getBottom?.()||0));
    note(dg,dg._zombiesActivityNote,{x:100,y:bottom+60,width:650,height:110});
  }
}
function verify(root) {
  const all=[];root.traverse(e=>all.push(e));
  const unique=new Set(all.map(e=>e._id));if(unique.size!==all.length)throw new Error('IDs duplicados');
  const expectedAttributes=Object.values(input.types).reduce((n,c)=>n+c.fields.length,0);
  const expectedOperations=Object.values(input.types).reduce((n,c)=>n+c.methods.length,0);
  const own=Object.keys(input.types).map(q=>models.get(q));
  const actualAttributes=own.reduce((n,c)=>n+c.attributes.length,0),actualOperations=own.reduce((n,c)=>n+c.operations.length,0);
  if(actualAttributes!==expectedAttributes||actualOperations!==expectedOperations)throw new Error('Contagem de membros divergente');
  if(nativeDiagrams.length!==manifest.length)throw new Error('Diagramas ausentes');
  // Vista de classes sem nenhuma classe desenhada significa geometria nao encontrada no SVG
  // (formato de arquivo mudou); nao deve passar como conversao valida.
  for (let i=0;i<nativeDiagrams.length;i++) {
    if (manifest[i].kind==='classes' && !nativeDiagrams[i].ownedViews.some(v=>v instanceof type.UMLClassView||v instanceof type.UMLEnumerationView))
      throw new Error('Diagrama de classes sem vistas: '+manifest[i].id);
  }
  return {staruml:'7.1.1',sourceRevision:input.revision,types:own.length,attributes:actualAttributes,operations:actualOperations,
    structuralRelations:structuralRelations.length,diagrams:nativeDiagrams.map(d=>({name:d.name,type:d.getClassName(),views:d.ownedViews.length})),totalElements:all.length};
}
function convert() {
  try {
    project=new type.Project();project.name='Zombies++ — UML completo';
    project.documentation='Modelo nativo do StarUML. Gerado a partir da análise do código C++ em '+input.revision+'.\n'+input.scope;
    structure=model('UMLModel',project,'ownedElements','Estrutura — classes e namespaces');
    behavior=model('UMLModel',project,'ownedElements','Comportamento e arquitetura');
    createTypes();
    for (const d of manifest) {
      if (d.kind==='classes')createClasses(d);
      else if (d.kind==='componentes'||d.kind==='casos de uso')createComponentsOrUseCases(d);
      else if (d.kind==='estados')createStates(d);
      else if (d.kind==='sequencia')createSequence(d);
      else if (d.kind==='atividade')createActivity(d);
      else throw new Error('Diagrama não suportado: '+d.kind);
    }
    nativeDiagrams[1].defaultDiagram=true;
    const provisional=app.repository.writeObject(project);
    app.project.loadFromJson(JSON.parse(provisional));
    // Resolve native objects after deserialization and let StarUML compute its compartments.
    const canvas=app.diagrams.getEditor().canvas;
    const errors=[],previousError=console.error;
    console.error=(...args)=>{errors.push(args.map(String).join(' '));previousError(...args);};
    try {
      for (const d0 of nativeDiagrams) {
        const d=app.repository.get(d0._id); d.arrangeDiagram(canvas);d.arrangeDiagram(canvas);
        if (d instanceof type.UMLActivityDiagram) {
          d._zombiesActivityGroups=(d0._zombiesActivityGroups||[]).map(g=>({m:app.repository.get(g.m._id)}));
          d._zombiesActivityNote=d0._zombiesActivityNote;
          finishActivity(d,canvas);d.arrangeDiagram(canvas);
        }
      }
    } finally {console.error=previousError;}
    if(errors.length)throw new Error('Erros de renderização nativa: '+errors.join('\n'));
    project=app.project.getProject();
    for (const [q,m] of models) models.set(q,app.repository.get(m._id));
    for (let i=0;i<nativeDiagrams.length;i++) nativeDiagrams[i]=app.repository.get(nativeDiagrams[i]._id);
    const info=verify(project);info.nativeLayoutErrors=errors.length;
    app.project.save(OUTPUT);
    fs.writeFileSync(path.join(ROOT,'validacao-staruml.json'),JSON.stringify(info,null,2));
    if (fs.existsSync(path.join(ROOT,'erro-staruml.txt'))) fs.unlinkSync(path.join(ROOT,'erro-staruml.txt'));
    require('electron').ipcRenderer.send('console-log','[Zombies UML] '+OUTPUT+' | '+info.types+' tipos | '+info.diagrams.length+' diagramas');
    return OUTPUT;
  } catch (error) {
    fs.writeFileSync(path.join(ROOT,'erro-staruml.txt'),error.stack||String(error));
    throw error;
  }
}
module.exports={convert};
