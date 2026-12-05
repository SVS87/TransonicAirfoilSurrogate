"""Export the notebook's held-out predictions as a standalone HTML case viewer."""
import json
from pathlib import Path

import numpy as np


def export_demo(case_ids, cases, grid, cfd, mlp, fno, ridge, path="airfoil_demo.html"):
    grid = np.asarray(grid)
    centers = np.linspace(0.10, 0.85, 301)
    models = np.asarray([cfd, mlp, fno])
    if models.shape != (3, len(case_ids), 2 * len(grid)):
        raise ValueError("Expected upper then lower pressure values for every case.")
    ridge = np.asarray(ridge)
    if ridge.shape != (len(case_ids),) or not np.isfinite(ridge).all():
        raise ValueError("Expected one finite ridge location per case.")
    if not np.isfinite(models).all() or not np.all(np.diff(grid) > 0):
        raise ValueError("Inspect the pressure arrays and chord grid.")
    rows = []
    for j, name in enumerate(case_ids):
        curves = models[:, j, :len(grid)]
        rises = np.array([np.interp(centers + .01, grid, y)
                          - np.interp(centers - .01, grid, y) for y in curves])
        if rises[0].max() < .20:
            continue
        peaks = centers[rises.argmax(axis=1)]
        case = cases[name]
        x, z = np.asarray(case["x"]), np.asarray(case["z"])
        chord = np.ptp(x)
        outline = np.column_stack(((x-x.min())/chord, (z-z[x.argmin()])/chord))
        rows.append(dict(name=name, mach=float(case["Mach"]), angle=float(case["AoA"]),
                         re=float(case["Re"]), outline=outline.round(6).tolist(),
                         curves=curves.round(6).tolist(), peaks=[*peaks, float(np.clip(ridge[j], .1, .85))],
                         error=float(abs(peaks[0]-peaks[2]))))
    if not rows:
        raise ValueError("No official CFD cases clear the pressure-rise cutoff.")
    data = dict(grid=grid.tolist(), rows=rows, total=len(case_ids))
    dest = Path(path)
    dest.write_text(HTML.replace("__DATA__", json.dumps(data, allow_nan=False).replace("<", r"\u003c")), encoding="utf-8")
    return dest.resolve()


HTML = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Airfoil pressure comparison</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf2f3;color:#152f39;font:16px/1.5 system-ui,sans-serif}main{max-width:960px;margin:auto;padding:26px 20px 60px}h1{font-size:clamp(26px,5vw,44px);letter-spacing:-.045em;margin:.2em 0}p{margin:.4em 0 1em}section{background:white;border:1px solid #d2dfe2;border-radius:12px;padding:16px;margin-top:12px}button,select{border:1px solid #99aeb5;border-radius:6px;background:white;padding:8px;color:inherit;font:inherit}button{cursor:pointer}svg{display:block;width:100%;height:auto}svg text{font:14px system-ui;fill:#39535b}fieldset{border:0;padding:0;margin:8px 0}fieldset label{margin-right:14px;display:inline-block}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{padding:6px;text-align:right;border-bottom:1px solid #e3eaec}td:first-child,th:first-child{text-align:left}
</style><main><h1>Transonic airfoil pressure</h1><p id="summary"></p>
<label>Official test case <select id="pick"></select></label>
<button id="typical">Median case</button> <button id="worst">Worst FNO location error</button>
<section><strong id="condition"></strong><svg id="shape" viewBox="0 0 800 120" role="img" aria-label="Airfoil outline at equal horizontal and vertical scale"></svg></section>
<section><strong>Upper-surface pressure coefficient</strong><fieldset id="legend"><legend>Show on plot</legend></fieldset>
<svg id="plot" viewBox="0 0 800 330" role="img" aria-label="Upper surface pressure against chord position, with markers for peak locations"></svg>
<p>Dots mark the center of each curve’s strongest pressure rise over 2% chord. The dashed line marks the direct ridge estimate.</p>
<table><thead><tr><th>Method</th><th>Peak x/c</th><th>Location error (% chord)</th></tr></thead><tbody id="metrics"></tbody></table></section></main>
<script>
const {grid,rows,total}=__DATA__;
const by=id=>document.getElementById(id);
const names=['CFD','MLP','FNO','Direct ridge'], colors=['#182f38','#bb5318','#007b83','#7548aa'];
by('summary').textContent=rows.length+' of '+total+' test cases have a CFD pressure rise of at least 0.20 within a 2%-chord window.';
rows.forEach((r,i)=>by('pick').add(new Option(r.name,i)));
names.forEach((n,i)=>{const label=document.createElement('label');label.style.color=colors[i];
const box=document.createElement('input');box.type='checkbox';box.checked=true;box.onchange=render;
label.append(box,' '+n);by('legend').append(label)});
const ranking=rows.map((r,i)=>i).sort((a,b)=>rows[a].error-rows[b].error);
function select(i){by('pick').value=i;render()}
by('typical').onclick=()=>select(ranking[Math.floor((ranking.length-1)/2)]);
by('typical').title='Lower middle case ranked by absolute FNO location error';
by('worst').onclick=()=>select(ranking[ranking.length-1]);
by('pick').onchange=render;
function render(){
 const r=rows[Number(by('pick').value)], boxes=by('legend').querySelectorAll('input');
 by('condition').textContent=r.name+' · Mach '+r.mach.toFixed(3)+' · AoA '+r.angle.toFixed(2)+'° · Re '+(r.re/1e6).toFixed(2)+' million';
 const zs=r.outline.map(p=>p[1]), zmid=(Math.min(...zs)+Math.max(...zs))/2;
 const scale=Math.min(670,106/(Math.max(...zs)-Math.min(...zs)));
 by('shape').innerHTML='<polygon fill="#274952" points="'+r.outline.map(([x,z])=>[400+(x-.5)*scale,60-(z-zmid)*scale].join(',')).join(' ')+'"/>';
 const all=r.curves.flat(),lo=Math.floor(Math.min(...all)*2)/2,hi=Math.ceil(Math.max(...all)*2)/2;
 const X=x=>62+710*x,Y=y=>20+255*(y-lo)/(hi-lo);
 const line=(x,y,a,b,color,dash='')=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+color+'" stroke-dasharray="'+dash+'"/>';
 const txt=(x,y,t)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle">'+t+'</text>';
 let s='';
 for(let y=lo;y<=hi+.001;y+=.5)s+=line(62,Y(y),772,Y(y),'#dce6e8')+txt(35,Y(y)+4,y.toFixed(1));
 for(let i=0;i<=5;i++)s+=txt(X(i/5),299,(i/5).toFixed(1));
 s+=txt(418,323,'Chord position, x/c');
 r.curves.forEach((curve,i)=>{if(!boxes[i].checked)return;
 s+='<polyline fill="none" stroke="'+colors[i]+'" stroke-width="2.4" points="'+curve.map((v,j)=>[X(grid[j]),Y(v)].join(',')).join(' ')+'"/>';
 const p=r.peaks[i],j=grid.findIndex(g=>g>=p),t=(p-grid[j-1])/(grid[j]-grid[j-1]);
 s+='<circle cx="'+X(p)+'" cy="'+Y(curve[j-1]+t*(curve[j]-curve[j-1]))+'" r="5" fill="'+colors[i]+'" stroke="white"/>';});
 if(boxes[3].checked)s+=line(X(r.peaks[3]),20,X(r.peaks[3]),275,colors[3],'6 4');
 by('plot').innerHTML=s;
 by('metrics').innerHTML=names.map((n,i)=>'<tr><td>'+n+'</td><td>'+r.peaks[i].toFixed(4)+'</td><td>'+(i?(100*Math.abs(r.peaks[i]-r.peaks[0])).toFixed(2):'—')+'</td></tr>').join('');
}
by('typical').click();
</script></html>"""
