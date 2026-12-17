import { useRef, useEffect, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Float, MeshDistortMaterial } from '@react-three/drei';
import { ArrowUpRight, ArrowDown, Asterisk, Sparkles, Upload, X } from 'lucide-react';
import gsap from 'gsap';
import './App.css';
import { Shape } from 'three';
import { themes, sculptures, defaults } from './theme';

const analyzeUrl = import.meta.env.VITE_API_URL?.trim() || (import.meta.env.DEV ? 'http://127.0.0.1:8000/analyze' : '/analyze');
const MAX_PDF_SIZE = 10 * 1024 * 1024;
const MAX_JD_LENGTH = 20000;
const reportUrl = new URL('report', new URL(analyzeUrl, window.location.href)).href;
function preference(key, options, fallback) { try { const value=localStorage.getItem(key); return Object.hasOwn(options,value)?value:fallback; } catch { return fallback; } }
const sparkle = new Shape();
sparkle.moveTo(0,1.5); sparkle.quadraticCurveTo(.22,.22,1.5,0); sparkle.quadraticCurveTo(.22,-.22,0,-1.5); sparkle.quadraticCurveTo(-.22,-.22,-1.5,0); sparkle.quadraticCurveTo(-.22,.22,0,1.5);
const heart = new Shape();
heart.moveTo(0,-1.25); heart.bezierCurveTo(-2,.1,-1.5,1.8,0,.8); heart.bezierCurveTo(1.5,1.8,2,.1,0,-1.25);


function Sculpture({ reduced, shape, theme }) {
  const mesh = useRef();
  useFrame(({ pointer, clock }) => {
    if (!mesh.current || reduced) return;
    mesh.current.rotation.x += (pointer.y * .45 - mesh.current.rotation.x) * .035;
    mesh.current.rotation.y = clock.elapsedTime * .16 + pointer.x * .35;
  });
  return <Float speed={reduced ? 0 : defaults.animationSpeed} floatIntensity={reduced ? 0 : defaults.floatIntensity} rotationIntensity={0}>
    <group ref={mesh} rotation={[.3, .2, -.4]}>
      <mesh>{shape==='orb'?<sphereGeometry args={[1.35,64,48]}/>:shape==='ring'?<torusGeometry args={[1.1,.43,48,120]}/>:shape==='star'||shape==='heart'?<extrudeGeometry args={[shape==='star'?sparkle:heart,{depth:.32,bevelEnabled:true,bevelThickness:.16,bevelSize:.16,bevelSegments:6,steps:1,curveSegments:32}]}/>:<torusKnotGeometry args={[1.05,.38,160,24,2,3]}/>}<MeshDistortMaterial color={theme.accent} roughness={.24} metalness={.18} distort={reduced ? 0 : .13} speed={1.2}/></mesh>
      <mesh rotation={[1.2,.4,.2]}><torusGeometry args={[1.95,.025,12,100]}/><meshStandardMaterial color={theme.primary}/></mesh>
    </group>
  </Float>;
}
function LearningCard({ item, index }) {
  const [name, ...parts] = item.text.split(': ');
  const guidance = parts.join(': ').replace('If you already know this skill, demonstrate it through relevant resume examples. Otherwise, consider this learning pathway: ', '').replace(' This is an optional opportunity to broaden your profile.', '').replace('Choose at least one of these alternatives based on your interests and existing knowledge. You do not need to learn every option to satisfy this requirement. ', 'Choose one pathway. ');
  const alternative = guidance.includes(' pathway: ');
  const [learn, ...build] = guidance.split(/(?:Mini-project|Activity): /);
  return <details className="learning-card">
    <summary><span className="step-number">{String(index+1).padStart(2,'0')}</span><span className="learning-name"><strong>{parts.length ? name : 'Learning opportunity'}</strong><small>{item.priority}</small></span><span className="expand-symbol" aria-hidden="true">+</span></summary>
    <div className="learning-content">{alternative ? <p>{guidance}</p> : <><small>LEARN</small><p>{parts.length ? learn.trim() : item.text}</p>{build.length>0 && <><small>TRY THIS</small><p>{build.join(' ').trim()}</p></>}</>}</div>
  </details>;
}

function LearningPlan({ recommendations }) {
  const [showAll, setShowAll] = useState(false);
  const groups = [['high_priority','Essential'],['medium_priority','Preferred'],['additional_skills','Practical experience'],['optional_skills','Optional']];
  const items = groups.flatMap(([key,priority]) => (recommendations?.[key] || []).map(text => ({text,priority})));
  return <article className="roadmap"><p className="eyebrow">ONE STEP AT A TIME</p><h3>Your level-up plan.</h3><p className="plan-note">Start with three pathways. Already know a skill? Show it in your resume.</p>
    <div className="learning-list">{items.slice(0,showAll?items.length:3).map((item,index)=><LearningCard key={item.priority+item.text} item={item} index={index}/>)}</div>
    {!items.length && <p>Keep building practical experience and documenting your work.</p>}
    {items.length>3 && <button type="button" className="more-pathways" aria-expanded={showAll} onClick={()=>setShowAll(v=>!v)}>{showAll?'Show fewer pathways':`Explore ${items.length-3} more pathways`} <span aria-hidden="true">{showAll?'−':'+'}</span></button>}
  </article>;
}

function Growth({data, reduced}) {
 const [selected,setSelected]=useState('');
 const [downloading,setDownloading]=useState(false), [reportError,setReportError]=useState('');
 async function downloadReport(){
   if(downloading)return;
   setDownloading(true);setReportError('');
   try {
     const response=await fetch(reportUrl,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({score_summary:data.score_summary,strengths:data.strengths,requirements:data.requirements.map(({skills,priority,type,satisfied})=>({skills,priority,type,satisfied})),recommendations:data.recommendations})});
     if(!response.ok)throw new Error('Could not generate the roadmap. Please try again.');
     if(!response.headers.get('content-type')?.includes('application/pdf'))throw new Error('The server did not return a PDF.');
     const url=URL.createObjectURL(await response.blob());
     const link=document.createElement('a');link.href=url;link.download='CareerLens_Growth_Roadmap.pdf';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
   }catch(error){setReportError(error instanceof TypeError?'The report service is unavailable. Please try again shortly.':error.message);}finally{setDownloading(false);}
 }

 const section=useRef(null);
 useEffect(()=>{section.current?.scrollIntoView({behavior:reduced?'instant':'smooth'});section.current?.focus({preventScroll:true});},[data,reduced]);
 const summary=data.score_summary;
 const categories=Object.entries(data.skill_categories||{});
 const active=categories.find(([name])=>name===selected)||categories[0];
 const required=summary.category_scores.required;
 return <section id="growth" ref={section} tabIndex={-1} className="growth">
 <p className="eyebrow"><Sparkles size={18}/> 02 / YOUR CAREER SNAPSHOT</p>
 <h2>Look how far<br/> <em>you've come.</em></h2><p>Your starting point for this role, based on the skills detected in your resume.</p>
 <div className="metrics"><article className="alignment"><small>ROLE ALIGNMENT</small><strong>{summary.weighted_score==null?'N/A':`${summary.weighted_score}%`}</strong><p>Weighted coverage of detected requirements.</p></article><article><small>REQUIRED COVERAGE</small><strong>{required.total?`${required.matched}/${required.total}`:'N/A'}</strong><p>Essential requirement groups matched.</p></article><article><small>DETECTED SKILLS</small><strong>{data.resume_skills.length}</strong><p>Knowledge mentioned in your resume.</p></article></div>
 <div className="growth-grid"><article><p className="eyebrow">WHAT YOU BRING</p><h3>Your superpowers.</h3><div className="chips">{data.strengths.map(skill=><span key={skill}>{skill}</span>)}</div>{!data.strengths.length&&<p>No overlapping skill terms detected yet. Try describing relevant coursework or projects accurately.</p>}</article><article><p className="eyebrow">WHAT COMES NEXT</p><h3>Your next unlocks.</h3>{summary.missing_requirements.length?summary.missing_requirements.slice(0,3).map((r,i)=><div className="requirement" key={i}><strong>{r.skills.join(r.type==='alternative'?' or ':', ')}</strong><small>{r.priority} · not detected</small></div>):<p>No unmet non-optional requirements detected in this analysis.</p>}{summary.missing_requirements.length>3&&<p className="small">+{summary.missing_requirements.length-3} more in the full requirement breakdown below.</p>}</article></div>
 <article className="universe"><p className="eyebrow">EXPLORE YOUR KNOWLEDGE</p><h3>Your skill universe.</h3><div className="universe-layout"><div className="constellation"><div className="planet-center">YOU</div>{categories.map(([name],i)=>{const angle=2*Math.PI*i/categories.length-Math.PI/2;return <button key={name} type="button" className="planet" aria-pressed={active?.[0]===name} style={{left:`${50+36*Math.cos(angle)}%`,top:`${50+36*Math.sin(angle)}%`}} onClick={()=>setSelected(name)}>{name}<small>{categories[i][1].length}</small></button>})}</div><div><h4>{active?.[0]||'No categories detected'}</h4><div className="chips">{active?.[1].map(skill=><span key={skill}>{skill}</span>)}</div></div></div></article>
 <LearningPlan recommendations={data.recommendations}/>
 <details><summary>Explore the full requirement breakdown</summary>{data.requirements.map((r,i)=><div className="requirement" key={i}><strong>{r.skills.join(r.type==='alternative'?' or ':', ')}</strong><small>{r.priority} · {r.satisfied?'Matched':r.priority==='optional'?'Optional opportunity':'Not detected'}</small></div>)}<p>Text similarity: {data.text_similarity}% (separate from role alignment).</p></details><p className="small">{data.disclaimer}</p><article className="report-card"><p className="eyebrow">KEEP YOUR PROGRESS</p><h3>Take your next chapter with you.</h3><p>Save your strengths, role alignment and personalized growth plan as a PDF.</p><button type="button" className="cta" onClick={downloadReport} disabled={downloading}>{downloading?'Preparing your PDF…':'Save my growth roadmap'} <span><ArrowDown/></span></button><p role="status" className="small">{reportError||'PDF · Compact growth roadmap'}</p></article><a className="cta" href="#discover">Explore another role <span><ArrowUpRight/></span></a></section>
}
export default function App(){
 const root=useRef(null), hero=useRef(null), fileInput=useRef(null);
 const [palette,setPalette]=useState(()=>preference('careerlens-palette',themes,defaults.palette));
 const [shape,setShape]=useState(()=>preference('careerlens-shape',sculptures,defaults.sculpture));
 const theme=themes[palette];
 useEffect(()=>{try{localStorage.setItem('careerlens-palette',palette);localStorage.setItem('careerlens-shape',shape);}catch{}},[palette,shape]);
 const [reduced,setReduced]=useState(()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches);
 const [file,setFile]=useState(null), [jd,setJd]=useState(''), [notice,setNotice]=useState('');
 const [busy,setBusy]=useState(false), [result,setResult]=useState(null);
 async function analyze(e){e.preventDefault();if(busy||!file||!jd.trim())return;setBusy(true);setNotice('Discovering your strengths…');setResult(null);try{const body=new FormData();body.append('resume',file);body.append('job_description',jd);const response=await fetch(analyzeUrl,{method:'POST',body});const data=await response.json().catch(()=>({}));if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Analysis could not complete. Check your inputs.');if(data.status!=='success')throw new Error('Unexpected analysis response.');setResult(data);setNotice('Your career snapshot is ready.');}catch(error){setNotice(error instanceof TypeError?'The analysis service is unavailable. Please try again shortly.':error.message);}finally{setBusy(false);}}
 const [webgl]=useState(()=>{try {const c=document.createElement('canvas');return !!(c.getContext('webgl2'));}catch{return false;}});
 useEffect(()=>{if(reduced)return;const ctx=gsap.context(()=>{gsap.from('.reveal',{y:35,opacity:0,duration:.85,stagger:.12,ease:'power3.out'});},root);return()=>ctx.revert();},[reduced]);
 function move(e){if(reduced)return;const r=hero.current.getBoundingClientRect();hero.current.style.setProperty('--mx',`${(e.clientX-r.left-r.width/2)*.035}px`);hero.current.style.setProperty('--my',`${(e.clientY-r.top-r.height/2)*.035}px`);}
 function choose(f){if(!f)return;setNotice('');setFile(null);setResult(null);if(!f.name.toLowerCase().endsWith('.pdf')){setNotice('Please choose a PDF resume.');fileInput.current.value='';return;}if(f.size>MAX_PDF_SIZE){setNotice('Please choose a PDF no larger than 10 MB.');fileInput.current.value='';return;}setFile(f);}
 return <div ref={root} className={`site ${reduced?'still':''}`} style={{'--cream':theme.background,'--teal':theme.primary,'--coral':theme.accent,'--surface':theme.surface,'--emphasis':theme.emphasis,'--on-accent':theme.onAccent}}>
 <header><a className="brand" href="#home">career<span>lens</span><Asterisk size={29}/></a><nav><a href="#home">Home</a><a href="#discover">Discover</a><a href="#philosophy">Our philosophy</a></nav><div className="header-controls"><details className="appearance"><summary>Appearance</summary><div className="appearance-panel"><label htmlFor="palette">Colour palette</label><select id="palette" value={palette} onChange={e=>setPalette(e.target.value)}>{Object.entries(themes).map(([key,t])=><option key={key} value={key}>{t.label}</option>)}</select><label htmlFor="shape">3D sculpture</label><select id="shape" value={shape} onChange={e=>setShape(e.target.value)}>{Object.entries(sculptures).map(([key,label])=><option key={key} value={key}>{label}</option>)}</select><button type="button" className="motion" onClick={()=>{setPalette(defaults.palette);setShape(defaults.sculpture);}}>Reset appearance</button></div></details><button className="motion" onClick={()=>setReduced(v=>!v)} aria-pressed={reduced}>{reduced?'Motion off':'Motion on'}</button></div></header>
 <main><section id="home" ref={hero} onPointerMove={move} className="hero"><div className="hero-copy"><p className="eyebrow reveal"><span className="dot"/> THE FUTURE IS A WORK IN PROGRESS</p><h1 className="reveal">Meet your<br/><em>next era.</em></h1><p className="intro reveal">Your resume is a chapter, not your whole story. Discover what you bring to the table and what you can build next.</p><div className="hero-actions reveal"><a className="cta" href="#discover">Discover my potential <span><ArrowUpRight/></span></a><p className="small">No judgment. Just direction.</p></div></div>
 <div className="art" aria-hidden="true"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="art-label">FIG. 01 / THE ART OF BECOMING</div><div className="sculpture">{webgl?<Canvas frameloop={reduced?'demand':'always'} dpr={[1,1.5]} camera={{position:[0,0,6.5],fov:43}}><ambientLight intensity={1.6}/><directionalLight position={[-3,5,5]} intensity={3}/><directionalLight position={[4,-2,-3]} intensity={2} color="#ffb59e"/><Sculpture reduced={reduced} shape={shape} theme={theme}/></Canvas>:<div className="fallback-orb"/>}</div><span className="float-tag tag-one"><Sparkles size={17}/> Potential unlocked</span><span className="float-tag tag-two">↗ Always evolving</span><span className="float-tag tag-three">Made of possibilities.</span><Asterisk className="star" size={65}/><div className="art-bottom">NOT A FINAL FORM. <br/>NEVER A FINAL FORM.</div></div>
 <a className="scroll" href="#discover"><ArrowDown size={17}/> SCROLL TO EXPLORE</a></section>
 <div className="ticker"><div>{Array.from({length:4},(_,i)=><span key={i}>PROGRESS OVER PERFECTION <Asterisk/> YOUR PACE. YOUR PATH. <Asterisk/> STAY CURIOUS <Asterisk/> </span>)}</div></div>
 <section id="discover" className="discover"><div><p className="eyebrow">01 / YOUR STARTING POINT</p><h2>Let's see what<br/>you're <em>made of.</em></h2><p>Bring your resume and a role you're curious about. We'll turn the requirements into a direction for growth.</p></div><form onSubmit={analyze}><fieldset disabled={busy}><label>01. Your resume</label><input ref={fileInput} type="file" accept=".pdf,application/pdf" hidden onChange={e=>choose(e.target.files[0])}/><div className="drop" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();choose(e.dataTransfer.files[0]);}}><button type="button" onClick={()=>fileInput.current.click()}><Upload size={25}/><strong>{file?file.name:'Choose your PDF resume'}</strong><small>or drag and drop here</small></button>{file&&<button type="button" className="remove" aria-label="Remove resume" onClick={()=>{setFile(null);fileInput.current.value='';}}><X size={18}/></button>}</div><label htmlFor="jd">02. A role you're exploring</label><textarea id="jd" value={jd} onChange={e=>setJd(e.target.value)} placeholder="Paste the job description here…" rows={5} maxLength={MAX_JD_LENGTH} required/><button className="cta" disabled={busy||!file||!jd.trim()}>{busy?'Discovering…':'Discover my potential'} <span><ArrowUpRight/></span></button><p className="small" role="status">{notice||'PDF up to 10 MB · Job description up to 20,000 characters.'}</p><p className="small"><strong>Privacy:</strong> Your resume and job description are sent to the analysis server for processing. CareerLens does not intentionally retain uploaded documents permanently; temporary server files may be used. Avoid including unnecessary sensitive personal information.</p></fieldset></form></section>
 {result&&<Growth data={result} reduced={reduced}/>}
 <section id="philosophy" className="philosophy"><Asterisk size={54}/><p className="eyebrow">A LITTLE REMINDER</p><h2>You're a person.<br/>Not a percentage.</h2><p>CareerLens is designed to help you understand role alignment, recognize your strengths and find practical next steps. A resume match is never a measure of your worth.</p><a href="#home">Back to the beginning ↑</a></section></main><footer>CAREERLENS ✳ <span>Built for growth, not judgment.</span></footer></div>;
}
