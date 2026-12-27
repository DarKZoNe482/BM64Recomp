"""Draws extra stages as a page to look at before building them: isometric view, plan and section along the middle row.
Usage: preview_stages.py <out.html> [name ...]   (names as in make_extra_stages.STAGES, default all)
It needs no game files. The page is one file: open it in a browser or publish it.
"""
import json
import sys

from make_extra_stages import STAGES, check_connected

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Extra stages</title>
<style>:root{color-scheme:light dark;--bg:light-dark(#f7f3e8,#17211a);--ink:light-dark(#1d2a1f,#f1eee2);--b1:light-dark(#8fcdf0,#143a55);--b2:light-dark(#f6c244,#5a3d08)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:500 17px/1.5 Nunito,system-ui,sans-serif;overflow-x:clip}
.in{max-width:1240px;margin:auto;padding:28px 16px}
h1,h2,h3{font-family:'Lilita One',Impact,sans-serif;font-weight:400;line-height:1.05;margin:0}
h1{font-size:clamp(32px,5vw,48px)}h2{font-size:clamp(32px,5vw,46px)}h3{font-size:22px;margin-bottom:10px}
p{margin:8px 0;max-width:68ch}
.a{background:var(--b1)}.b{background:var(--b2)}
svg{display:block;width:100%;height:auto}
.iso{max-width:1040px;margin:8px auto 0}
.two{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:32px;align-items:start}
@media(max-width:800px){.two{grid-template-columns:minmax(0,1fr)}}
.key{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:14px;font-size:15px}
.key span{display:flex;align-items:center;gap:7px}.key i{width:20px;height:20px;border-radius:3px;display:grid;place-items:center;font:800 14px/1 Nunito;color:#fff}
ul{padding-left:20px;margin:0 0 24px}li{margin:6px 0}
</style></head><body>
<header><div class="in"><h1>Extra stages</h1><div class="key" id="key"></div></div></header>
__SECTIONS__
<script>{
const M=__MAPS__;
const maps=Object.values(M),G=['#5fa83c','#d9cdb8','#f08a4b'],SD=['#3c7226','#a39680','#b95821'],SE=['#2f5a1d','#80745f','#8f3f14'];
const PC=['#ffffff','#26262b','#d92b2b','#2456d6','#2f9e44','#e0b400','#8444c4','#e8701a'];
const R={'>':[0,1,0],'<':[0,-1,0],'v':[0,0,1],'^':[0,0,-1],')':[1,1,0],'(':[1,-1,0],']':[1,0,1],'[':[1,0,-1]};
const IT={f:['F','feu'],b:['B','bombe'],r:['R','télécommande'],p:['P','puissance'],s:['S','crâne'],k:['♥','cœur'],P:['P','puissance'],A:['P','puissance']};
const hgt=c=>'WQOP'.includes(c)?1:'TA'.includes(c)?2:R[c]?R[c][0]:0;
const soft=c=>'oOPAfbrpskH'.includes(c);
const poly=(p,f,x='')=>`<polygon points="${p.map(q=>q.map(n=>n.toFixed(1)).join()).join(' ')}" fill="${f}" stroke="#0004" stroke-width=".8" ${x}/>`;
const disc=(x,y,n,r)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${PC[n-1]}" stroke="#111" stroke-width="1.5"/><text x="${x}" y="${y+r*.42}" text-anchor="middle" font-size="${r*1.25}" font-weight="800" fill="${n==1||n==6?'#111':'#fff'}">${n}</text>`;
function iso(m){const A=26,B=14,H=30,D=m.length,W=m[0].length;let o='';
 const P=(x,z,h)=>[(x-z)*A+D*A+4,(x+z)*B-h*H+26];
 for(let s=0;s<W+D-1;s++)for(let z=0;z<D;z++){const x=s-z;if(x<0||x>=W)continue;const c=m[z][x];
  if(c==' '){o+=poly([P(x,z,0),P(x+1,z,0),P(x+1,z+1,0),P(x,z+1,0)],'#0d0d14');continue}
  let r=R[c],b=c=='X'?1.4:hgt(c),q=[[0,0],[1,0],[1,1],[0,1]].map(([u,v])=>b+(r?(r[1]?(r[1]>0?u:1-u):(r[2]>0?v:1-v)):0));
  const t=c=='X'?'#8c8c92':r?'#ffe27a':G[b],k=c=='X'?0:Math.min(2,Math.ceil(Math.max(...q)));
  const g=q.map((h,i)=>P(x+[0,1,1,0][i],z+[0,0,1,1][i],h)),lo=-.35;
  o+=poly([g[3],g[2],P(x+1,z+1,lo),P(x,z+1,lo)],c=='X'?'#66666c':SD[k]);
  o+=poly([g[1],g[2],P(x+1,z+1,lo),P(x+1,z,lo)],c=='X'?'#4a4a50':SE[k]);
  o+=poly(g,t);
  if(r&&r[1]<=0&&r[2]<=0){const a=P(x+.5-r[1]*.3,z+.5-r[2]*.3,b+.2),e=P(x+.5+r[1]*.3,z+.5+r[2]*.3,b+.8);o+=`<path d="M${a}L${e}" stroke="#5a3a00" stroke-width="3" marker-end="url(#ar)"/>`}
  if(soft(c)){const u=.18,v=.82,h=b+.55,f=[P(x+u,z+u,h),P(x+v,z+u,h),P(x+v,z+v,h),P(x+u,z+v,h)];
   o+=poly([f[3],f[2],P(x+v,z+v,b),P(x+u,z+v,b)],c=='H'?'#55555c':'#8a5a34')+poly([f[1],f[2],P(x+v,z+v,b),P(x+v,z+u,b)],c=='H'?'#3d3d44':'#6b4324')+poly(f,c=='H'?'#9a9aa2':'#b98352')}
  if(c>='1'&&c<='8'){const e=P(x+.5,z+.5,.35);o+=disc(e[0],e[1],+c,11)}}
 const w=(W+D)*A+8,h=(W+D)*B+44;
 return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Isometric view">${DEF}${o}</svg>`}
const DEF='<defs><marker id="ar" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5a3a00"/></marker></defs>';
function plan(m){const C=34;let o='';m.forEach((l,z)=>[...l].forEach((c,x)=>{const X=x*C,Y=z*C,r=R[c];
 o+=`<rect x="${X}" y="${Y}" width="${C}" height="${C}" fill="${c==' '?'#0d0d14':c=='X'?'#66666c':r?'#ffe27a':G[hgt(c)]}" stroke="#0003"/>`;
 const a=X+C/2,b=Y+C/2;
 if(r)o+=`<path d="M${a-r[1]*10} ${b-r[2]*10}L${a+r[1]*8} ${b+r[2]*8}" stroke="#5a3a00" stroke-width="4" marker-end="url(#ar)"/>`;
 if(soft(c))o+=`<rect x="${X+5}" y="${Y+5}" width="${C-10}" height="${C-10}" rx="5" fill="${c=='H'?'#3d3d44':'#8a5a34'}"/>`+(IT[c]?`<text x="${a}" y="${b+6}" text-anchor="middle" font-size="17" font-weight="800" fill="#fff">${IT[c][0]}</text>`:'');
 if(c>='1'&&c<='8')o+=disc(a,b,+c,12)}));
 return `<svg viewBox="-1 -1 ${m[0].length*C+2} ${m.length*C+2}" role="img" aria-label="Plan">${DEF}${o}</svg>`}
function cut(m){const C=22,H=30,y0=2*H+12,l=m[m.length>>1];let o='';
 [...l].forEach((c,x)=>{if(c==' ')return;const r=R[c],b=hgt(c),X=x*C+76,a=b+(r&&r[1]<0?1:0),e=b+(r&&r[1]>0?1:0);
 o+=`<polygon points="${X},${y0-a*H} ${X+C},${y0-e*H} ${X+C},${y0+16} ${X},${y0+16}" fill="${r?'#ffe27a':G[b]}" stroke="#0003"/>`});
 const n=Math.max(...[...l].map(hgt));
 for(let h=0;h<=n;h++)o+=`<text x="0" y="${y0-h*H+5}" font-size="15" font-weight="800" fill="currentColor">${h?'Level '+(h+1):'Ground'}</text><path d="M58 ${y0-h*H}H72" stroke="currentColor"/>`;
 return `<svg viewBox="0 0 ${76+l.length*C+2} ${y0+18}" role="img" aria-label="Section">${o}</svg>`}
maps.forEach((m,i)=>{for(const [k,f] of [['i',iso],['p',plan],['c',cut]])document.getElementById(k+i).innerHTML=f(m)});
document.getElementById('key').innerHTML=[[G[0],'','Ground'],[G[1],'','Level 2'],[G[2],'','Level 3'],['#c99a1a','↑','Ramp, arrow points up'],['#0d0d14','','Hole'],['#3d3d44','','Hard block'],['#66666c','','Pillar'],['#8a5a34','','Soft block'],['#8a5a34','F','Fire'],['#8a5a34','B','Bomb'],['#8a5a34','R','Remote'],['#8a5a34','P','Power'],['#8a5a34','♥','Heart'],['#d92b2b','3','Start']].map(([c,t,l])=>`<span><i style="background:${c}${l=='Start'?';border-radius:50%':''}">${t}</i>${l}</span>`).join('');
}</script></body></html>
"""

SECTION = """<section class="%s"><div class="in"><h2>%s</h2><p>%s</p><div class="iso" id="i%d"></div></div></section>
<section><div class="in two"><div><h3>Plan</h3><div id="p%d"></div></div>
<div><h3>Section along the middle row</h3><div id="c%d"></div></div></div></section>"""


def main(out, names):
    maps, sections = {}, []
    for name, stage, make, *_ in STAGES:
        if names and name not in names:
            continue
        rows, i = make(), len(maps)
        check_connected(name, rows)
        maps[name] = rows
        about = " ".join((make.__doc__ or "").split())
        sections.append(SECTION % ("ab"[i % 2], name, f"{len(rows[0])} x {len(rows)}, stage {stage + 1}. {about}", i, i, i))
    page = PAGE.replace("__SECTIONS__", "\n".join(sections)).replace("__MAPS__", json.dumps(maps))
    open(out, "w", encoding="utf-8").write(page)
    print("wrote", out, ":", ", ".join(maps))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
