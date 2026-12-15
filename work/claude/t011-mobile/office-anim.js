/* ==T011 office-anim JS begin== 部署カードの状態連動アニメ（外部ライブラリなし）
   使い方: OfficeAnim.render(コンテナ要素, {agents:[...], tasks:[...]}) を5秒ごとに呼ぶだけ。
   カードはエージェントidごとに1回だけ作り、以後は文字と data-state だけ書き換える。 */
const OfficeAnim=(()=>{
  const STATES=["idle","working","done","attention","stopped"];
  const LABEL={idle:"待機中",working:"作業中",done:"完了",attention:"要確認",stopped:"停止中"};
  // status_code（英字5種）があれば優先。無ければ status の自由文字列から判定。分からなければ待機
  function toState(a){
    if(a&&STATES.includes(a.status_code))return a.status_code;
    const s=String((a&&a.status)||"").trim();
    if(!s||s==="-"||/停止|復旧待ち|休止|オフライン|offline|stopped/i.test(s))return "stopped";
    if(/要確認|確認待ち|承認待ち|エラー|失敗|attention|error/i.test(s))return "attention";
    if(/完了|done/i.test(s))return "done";
    if(/作業中|監督中|調査中|実装中|対応中|working|busy/i.test(s))return "working";
    return "idle";
  }
  const KIND_BY_ID={fuwa:"fuwa",claude:"claude",gemini:"gemini",local:"gpu",morita:"morita"};
  const KIND_BY_DEPT={"監督室":"fuwa","開発部":"claude","調査部":"gemini","GPUラボ":"gpu","社長室":"morita"};
  const kindOf=a=>KIND_BY_ID[a.id]||KIND_BY_DEPT[a.department]||"generic";
  let uidSeq=0;
  const C=52; // キャラの中心x（viewBox 0 0 140 64）
  const TORSO="M36 64V49q0-8 9-8h14q9 0 9 8v15z";
  function rays(){let s="";for(let i=0;i<12;i++){const t=i*Math.PI/6,r1=i%2?3:2.5,r2=i%2?7.5:9.5;
    s+=`<line x1="${(C+Math.cos(t)*r1).toFixed(2)}" y1="${(20+Math.sin(t)*r1).toFixed(2)}" x2="${(C+Math.cos(t)*r2).toFixed(2)}" y2="${(20+Math.sin(t)*r2).toFixed(2)}"/>`;}return s;}
  function monitor(o){
    return `<g class="ch">${o.torso}<rect x="48" y="35" width="8" height="6" fill="${o.stroke}"/>
      <g class="head">${o.defs||""}<rect x="31" y="3" width="42" height="33" rx="6" fill="${o.frame}" stroke="${o.stroke}" stroke-width="1.5"/>${o.grain||""}
      <rect x="35" y="7" width="34" height="25" rx="3" fill="${o.screen}"/><g class="scr-on">${o.face}</g></g>
      <rect class="arm arm-l" x="30" y="44" width="6" height="14" rx="3" fill="${o.sleeve}"/>
      <rect class="arm arm-r" x="68" y="44" width="6" height="14" rx="3" fill="${o.sleeve}"/>
      <rect x="36" y="59" width="32" height="4" rx="1.5" fill="#2b3550"/></g>`;
  }
  function fuwa(){
    let ring="";for(let i=0;i<14;i++){const t=i*Math.PI*2/14;ring+=`<circle cx="${(C+Math.cos(t)*20).toFixed(1)}" cy="${(37+Math.sin(t)*20).toFixed(1)}" r="6.5"/>`;}
    return `<g class="ch fuwa"><g fill="#f1e3c4">${ring}</g><circle cx="${C}" cy="37" r="21" fill="#f7edd8"/>
      <rect class="arm arm-l" x="27" y="42" width="7" height="12" rx="3.5" fill="#efe1c0"/>
      <rect class="arm arm-r" x="70" y="42" width="7" height="12" rx="3.5" fill="#efe1c0"/>
      <rect x="37" y="23" width="30" height="22" rx="10" fill="#fff"/>
      <g class="blinker" fill="#111"><circle cx="46" cy="32" r="2.7"/><circle cx="58" cy="32" r="2.7"/></g>
      <path d="M49.5 37.5q2.5 2.5 5 0" fill="none" stroke="#111" stroke-width="1.4" stroke-linecap="round"/>
      <ellipse cx="41.5" cy="37" rx="2.8" ry="1.7" fill="#ffb6c8"/><ellipse cx="62.5" cy="37" rx="2.8" ry="1.7" fill="#ffb6c8"/></g>`;
  }
  function character(kind,uid){
    switch(kind){
      case "fuwa":return fuwa();
      case "claude":return monitor({frame:"#111",stroke:"#3a3a3a",screen:"#050505",sleeve:"#d06c33",
        torso:`<path d="${TORSO}" fill="#e07a3f"/><path d="M45 41q7 7 14 0" fill="none" stroke="#b85a26" stroke-width="2"/><line x1="49" y1="44" x2="49" y2="51" stroke="#fbe3d3" stroke-width="1.2"/><line x1="55" y1="44" x2="55" y2="51" stroke="#fbe3d3" stroke-width="1.2"/><rect x="44" y="55" width="16" height="5" rx="2" fill="#c9652e"/>`,
        face:`<g class="blinker"><g class="icon ic-claude" stroke="#d97757" stroke-width="2.4" stroke-linecap="round">${rays()}</g></g>`});
      case "gemini":return monitor({frame:"#f4f6fa",stroke:"#c3cad8",screen:"#ffffff",sleeve:"#3462c2",
        defs:`<defs><linearGradient id="t11gg${uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4285f4"/><stop offset=".55" stop-color="#9b72cb"/><stop offset="1" stop-color="#d96570"/></linearGradient></defs>`,
        torso:`<path d="${TORSO}" fill="#3b6fd8"/><path d="M46 41l6 6 6-6z" fill="#fff"/>`,
        face:`<g class="blinker"><path class="icon ic-gem" d="M52 9C53 16 55 18 63 20 55 22 53 24 52 31 51 24 49 22 41 20 49 18 51 16 52 9Z" fill="url(#t11gg${uid})"/></g>`});
      case "gpu":{let pins="";[16,20,24].forEach(p=>{pins+=`<line x1="42" y1="${p}" x2="45" y2="${p}"/><line x1="59" y1="${p}" x2="62" y2="${p}"/><line x1="${p+32}" y1="10" x2="${p+32}" y2="13"/><line x1="${p+32}" y1="27" x2="${p+32}" y2="30"/>`;});
        return monitor({frame:"#8a93a3",stroke:"#6b7384",screen:"#161b24",sleeve:"#378a4f",
        torso:`<path d="${TORSO}" fill="#3f9b5a"/><rect x="42" y="41" width="4" height="23" fill="#2f7c46"/><rect x="58" y="41" width="4" height="23" fill="#2f7c46"/><rect x="47" y="50" width="10" height="7" rx="1" fill="#2f7c46"/>`,
        face:`<g class="blinker"><g class="icon ic-chip"><g stroke="#7fd18b" stroke-width="1.2">${pins}</g><rect x="45" y="13" width="14" height="14" rx="2" fill="#26332a" stroke="#7fd18b" stroke-width="1.3"/><rect x="49" y="17" width="6" height="6" fill="#7fd18b" opacity=".5"/><circle class="led" cx="57" cy="15" r="1" fill="#ffd23f"/></g></g>`});}
      case "morita":return monitor({frame:`url(#t11wd${uid})`,stroke:"#6b4423",screen:"#1a1208",sleeve:"#263048",
        defs:`<defs><linearGradient id="t11wd${uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b07a45"/><stop offset="1" stop-color="#7a4f28"/></linearGradient></defs>`,
        grain:`<path d="M33 5q10 2 20 0t18 1M32 34q12-2 22 0t17-1M32.5 12q1 8 0 16M71.5 10q-1 9 0 18" stroke="#5e3a1c" stroke-width=".8" fill="none" opacity=".6"/>`,
        torso:`<path d="${TORSO}" fill="#2c3550"/><path d="M46 41l6 12 6-12z" fill="#f4f6fa"/><path d="M51 42h2l1 3-2 9-2-9z" fill="#d9434f"/>`,
        face:`<g fill="none" stroke="#ffd23f" stroke-width="1.8" stroke-linecap="round"><circle cx="52" cy="20" r="9.5"/><g class="blinker"><line x1="48.5" y1="16.5" x2="48.5" y2="19"/><line x1="55.5" y1="16.5" x2="55.5" y2="19"/></g><path d="M47.5 22.5q4.5 4 9 0"/></g>`});
      default:return monitor({frame:"#000",stroke:"#cfd6e4",screen:"#000",sleeve:"#54678c",
        torso:`<path d="${TORSO}" fill="#3a4a6b"/>`,
        face:`<g class="blinker" fill="none" stroke="#ffd23f" stroke-width="1.8"><ellipse cx="47" cy="17" rx="2.2" ry="3.2"/><ellipse cx="57" cy="17" rx="2.2" ry="3.2"/></g><path d="M47 23q5 4 10 0" fill="none" stroke="#ffd23f" stroke-width="1.8"/>`});
    }
  }
  function prop(kind){
    switch(kind){
      case "fuwa":{let rows="";for(let i=0;i<3;i++){const y=39+i*7;rows+=`<path class="ck ck${i+1}" d="M106 ${y}l2 2 3.5-4" stroke="#3ddc84" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><line x1="113" y1="${y}" x2="120" y2="${y}" stroke="#b9b2a0" stroke-width="1.4"/>`;}
        return `<g class="prop clipboard"><rect x="101" y="28" width="24" height="34" rx="2.5" fill="#a8743f"/><rect x="104" y="33" width="18" height="26" rx="1" fill="#f4f1e8"/><rect x="108" y="26" width="10" height="6" rx="2" fill="#9aa3b5"/>${rows}</g>`;}
      case "claude":return `<g class="prop mug"><g fill="none" stroke="#c9d3e6" stroke-width="1.5" stroke-linecap="round"><path class="steam s1" d="M109 38q-3-4 0-8t0-8"/><path class="steam s2" d="M116 38q-3-4 0-8t0-8"/></g>
        <path d="M122 47h2.5a4.5 4.5 0 0 1 0 9H122" fill="none" stroke="#e9e4da" stroke-width="2.5"/><rect x="104" y="42" width="18" height="21" rx="3" fill="#e9e4da"/><rect x="104" y="48" width="18" height="4" fill="#e07a3f"/></g>`;
      case "gemini":return `<g class="prop magnifier"><rect x="97" y="47" width="32" height="16" rx="1.5" fill="#e8edf7"/><g stroke="#b4bfd3" stroke-width="1.2"><line x1="100" y1="51" x2="126" y2="51"/><line x1="100" y1="55" x2="122" y2="55"/><line x1="100" y1="59" x2="125" y2="59"/></g>
        <g class="mag"><circle cx="110" cy="42" r="7.5" fill="rgba(108,184,255,.25)" stroke="#cfd6e4" stroke-width="2.5"/><line x1="115.5" y1="47.5" x2="122" y2="54" stroke="#8a6a44" stroke-width="3.5" stroke-linecap="round"/></g></g>`;
      case "gpu":{let b="";for(let k=0;k<4;k++)b+=`<ellipse cx="114" cy="42" rx="3.2" ry="6" transform="rotate(${k*90} 114 48)"/>`;
        return `<g class="prop fan"><rect x="99" y="33" width="30" height="30" rx="5" fill="#2b3446" stroke="#5d6a85" stroke-width="1.5"/><circle cx="114" cy="48" r="12" fill="#1a2030"/><g class="blades" fill="#9fb0cc">${b}</g><circle cx="114" cy="48" r="2.5" fill="#5d6a85"/></g>`;}
      case "morita":return `<g class="prop tray"><rect x="101" y="46" width="24" height="3" fill="#f4f1e8" transform="rotate(-3 113 47)"/><rect x="100" y="49.5" width="26" height="3" fill="#ece6d6"/><rect class="newsheet" x="101" y="43" width="24" height="3" fill="#fff"/>
        <path d="M96 52h34l-3 11h-28z" fill="#8a6a44"/><path d="M96 52h34" stroke="#a8825a" stroke-width="1.5"/></g>`;
      default:return "";
    }
  }
  function stage(kind){
    const uid=++uidSeq;
    return `<svg class="stg" viewBox="0 0 140 64" aria-hidden="true" focusable="false">${character(kind,uid)}${prop(kind)}
      <text class="q" x="81" y="16" font-size="15" font-weight="700" fill="#ffb020">？</text>
      <text class="ok" x="80" y="16" font-size="15" font-weight="700" fill="#3ddc84">✓</text></svg>`;
  }
  const cards=new Map(),prev=new Map(),timers=new Map();
  function setText(n,v){v=String(v==null?"":v);if(n.textContent!==v)n.textContent=v;}
  function buildCard(a){
    const el=document.createElement("div");
    el.className="dept";el.dataset.id=a.id;el.dataset.kind=kindOf(a);
    el.innerHTML=`<div class="name"></div><div class="who"></div><div class="bubble"></div>${stage(el.dataset.kind)}<div class="desk"></div>
      <div class="prog"><i></i></div><span class="badge st"></span> <span class="badge mine"></span>`;
    return el;
  }
  function progressOf(id,tasks){
    const v=[];
    (tasks||[]).forEach(t=>{if(t.phase==="done")return;
      if(t.owner===id)v.push(+t.progress||0);
      else if((t.subtasks||[]).some(s=>s.owner===id&&s.status!=="done"))v.push(+t.progress||0);});
    return v.length?v.reduce((x,y)=>x+y,0)/v.length:0;
  }
  function celebrate(el,id){
    clearTimeout(timers.get(id));
    el.classList.remove("celebrate");void el.offsetWidth;el.classList.add("celebrate");
    timers.set(id,setTimeout(()=>el.classList.remove("celebrate"),3000));
  }
  function render(container,data){
    if(!container)return;
    if(!container.querySelector(".dept"))container.textContent="";
    const agents=data.agents||[],tasks=data.tasks||[],seen=new Set();
    agents.forEach((a,i)=>{
      let el=cards.get(a.id);
      if(!el||el.dataset.kind!==kindOf(a)){if(el)el.remove();el=buildCard(a);cards.set(a.id,el);prev.delete(a.id);}
      if(container.children[i]!==el)container.insertBefore(el,container.children[i]||null);
      seen.add(a.id);
      setText(el.querySelector(".name"),a.department||"");
      setText(el.querySelector(".who"),a.name||a.id);
      setText(el.querySelector(".bubble"),a.message||a.role||"");
      const st=toState(a),p=prev.get(a.id);
      if(el.dataset.state!==st)el.dataset.state=st;
      if(p!==undefined&&p!==st&&st==="done")celebrate(el,a.id);
      prev.set(a.id,st);
      const badge=el.querySelector(".badge.st");
      setText(badge,a.status&&a.status!=="-"?a.status:LABEL[st]);
      const cls="badge st st-"+st;if(badge.className!==cls)badge.className=cls;
      badge.title="状態: "+LABEL[st];
      const mine=tasks.filter(t=>t.owner===a.id&&t.phase!=="done").length;
      setText(el.querySelector(".badge.mine"),"担当業務 "+mine+"件");
      const pr=progressOf(a.id,tasks),bar=el.querySelector(".prog");
      bar.classList.toggle("indet",!(pr>0));
      const pv=String(Math.min(100,pr)/100);if(bar.style.getPropertyValue("--p")!==pv)bar.style.setProperty("--p",pv);
    });
    cards.forEach((el,id)=>{if(!seen.has(id)){el.remove();cards.delete(id);prev.delete(id);}});
  }
  // タブが裏に回った時・オフィスタブ以外を表示中はアニメを止める
  function syncPause(){
    const office=document.getElementById("page-office");
    const off=document.hidden||(office?!office.classList.contains("on"):false);
    document.body.classList.toggle("anim-off",off);
  }
  document.addEventListener("visibilitychange",syncPause);
  return {render,toState,syncPause,LABEL};
})();
/* ==T011 office-anim JS end== */
