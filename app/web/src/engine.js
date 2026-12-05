const SRC=Object.fromEntries(KB.sources.map(s=>[s.id,s]));
const EV=Object.fromEntries(KB.evidence.map(e=>[e.id,e]));
const STORY=Object.fromEntries(KB.story_chunks.map(d=>[d.id,d]));
const ITEMS=[...KB.chunks.map(c=>({id:c.id,kind:'C',body:c.summary,text:c.event+' '+c.summary+' '+c.keywords,evidence:c.evidence_ids.split(';')})),
  ...KB.story_chunks.map(d=>({id:d.id,kind:'D',body:d.text,text:d.event+' '+d.text,evidence:d.evidence_ids.split(';')}))];
const THRESHOLD=0.18;
function grams(t){const out=[];t=t.toLowerCase().replace(/\s+/g,' ');
  for(const w of t.split(' ').filter(Boolean)){const p=' '+w+' ',a=[...p];
    for(let n=2;n<=3;n++){if(a.length<n){continue}for(let i=0;i+n<=a.length;i++)out.push(a.slice(i,i+n).join(''));}
  }return out}
function tf(t){const m=new Map();for(const g of grams(t))m.set(g,(m.get(g)||0)+1);return m}
const DOCS=ITEMS.map(it=>tf(it.text));const DF=new Map();
for(const d of DOCS)for(const g of d.keys())DF.set(g,(DF.get(g)||0)+1);
const N=DOCS.length,IDF=new Map([...DF].map(([g,df])=>[g,Math.log((1+N)/(1+df))+1]));
function vec(m){const v=new Map();let s=0;for(const[g,c]of m){if(!IDF.has(g))continue;const x=c*IDF.get(g);v.set(g,x);s+=x*x}
  s=Math.sqrt(s)||1;for(const[g,x]of v)v.set(g,x/s);return v}
const DV=DOCS.map(vec);
function search(q,k=2){const qv=vec(tf(q));return DV.map((d,i)=>{let s=0;for(const[g,x]of qv)if(d.has(g))s+=x*d.get(g);return[ITEMS[i],s]})
  .sort((a,b)=>b[1]-a[1]).slice(0,k)}
const SLOT_RULES=[[/몇\s*살|나이/,/\d+\s*(살|세)|(열|스무|서른|마흔)\S{0,2}\s*살/,'나이'],[/가사/,/가사/,'노래 가사'],
  [/무슨\s*색|어떤\s*색|색깔/,/색|빛/,'색깔'],[/며칠|몇\s*일|몇\s*년\s*동안/,/\d+\s*(일|년)|며칠/,'날짜·기간']];
function slotMissing(q,res){const text=res.flatMap(([it])=>[it.body,...it.evidence.filter(e=>EV[e]).map(e=>EV[e].ko)]).join(' ');
  const m=q.match(/(\S+?)(?:의)?\s*이름(?:은|이|을)?\s*(?:뭐|무엇|알려)/);
  if(m){const w=m[1].replace(/[.*+?^${}()|[\]\\]/g,'\\$&');if(!new RegExp(w+'.{0,15}이름|이름.{0,15}'+w).test(text))return m[1]+' 이름'}
  for(const[qp,ep,name]of SLOT_RULES)if(qp.test(q)&&!ep.test(text))return name;return null}
function ask(q){const res=search(q);const cand=res.map(([it,s])=>[it.id,+s.toFixed(3)]);
  if(res[0][1]<THRESHOLD)return{verdict:'보류',answer:'자료에서 확인하지 못했어요.',ev:[],cand,why:`검색 점수 ${res[0][1].toFixed(3)} < 기준 ${THRESHOLD}`};
  const miss=slotMissing(q,res);
  if(miss)return{verdict:'보류',answer:'자료에서 확인하지 못했어요.',ev:[],cand,why:`근거에 ${miss} 정보가 없어 보류`};
  const c=(res.find(([it])=>it.kind==='C')||res[0])[0];
  return{verdict:'답변',answer:c.body+(c.kind==='D'?' (이야기로 다시 꾸민 부분이에요)':''),ev:c.evidence.filter(e=>EV[e]),cand,why:'검색 요약 답변'}}
