#!/usr/bin/env python3
"""founder_brand_memory.py — manage founder-brand 3D coordinate memory."""
import argparse, json, math, os, re, sys
from datetime import datetime
from pathlib import Path

AXES = {
    "x": ("x-who-you-are.md", "X — Who You Are"),
    "y": ("y-product.md", "Y — Your Product"),
    "z": ("z-industry-info-gap.md", "Z — Industry Information Gap"),
}

def word_units(text: str) -> int:
    cjk = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
    non_cjk = len(re.findall(r'[A-Za-z0-9]+', text))
    return cjk + non_cjk

def completion(units: int) -> float:
    if units <= 0:
        return 0.0
    ratio = math.log(1 + units) / math.log(1 + 10_000_000)
    return min(100.0, 100.0 * (ratio ** 4))

def axis_path(memory_dir: Path, axis: str) -> Path:
    return memory_dir / AXES[axis][0]

def cmd_init(args):
    d = Path(args.dir).expanduser().resolve()
    d.mkdir(parents=True, exist_ok=True)
    for axis, (fname, title) in AXES.items():
        p = d / fname
        if not p.exists():
            p.write_text(f"# {title}\n\n", encoding="utf-8")
            print(f"created {p}")
        else:
            print(f"exists  {p}")

def cmd_progress(args):
    d = Path(args.dir).expanduser().resolve()
    out = {}
    for axis, (fname, title) in AXES.items():
        p = d / fname
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        units = word_units(text)
        pct = completion(units)
        out[axis] = {"file": str(p), "title": title, "units": units, "completion": pct}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print("\n📊 Founder Brand Memory Completion\n")
        for axis, data in out.items():
            bar_w = 24
            filled = int(round(data["completion"] / 100 * bar_w))
            bar = "█" * filled + "░" * (bar_w - filled)
            print(f"  {data['title']:<32} {bar}  {data['completion']:6.2f}%  ({data['units']:,} units)")
        avg = sum(d["completion"] for d in out.values()) / 3
        print(f"\n  Credibility (avg): {avg:.2f}%\n")

def cmd_append(args):
    d = Path(args.dir).expanduser().resolve()
    p = axis_path(d, args.axis)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {AXES[args.axis][1]}\n\n", encoding="utf-8")
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    block = f"\n## {stamp}\n\n{args.text.strip()}\n"
    with p.open("a", encoding="utf-8") as f:
        f.write(block)
    print(f"appended to {p} ({word_units(args.text)} units)")

REPORT_HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<title>__TITLE__</title>
<style>
  body{margin:0;background:#0d1117;color:#e6edf3;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;}
  .wrap{max-width:1100px;margin:0 auto;padding:24px;}
  h1{margin:0 0 8px;font-size:20px;font-weight:600;}
  .sub{color:#8b949e;margin-bottom:20px;font-size:13px;}
  .card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:16px;margin-bottom:16px;}
  canvas{width:100%;height:520px;display:block;background:#0d1117;border-radius:8px;cursor:grab;}
  canvas:active{cursor:grabbing;}
  .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:12px;}
  .stat{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:12px;}
  .stat .k{color:#8b949e;font-size:11px;text-transform:uppercase;letter-spacing:.05em;}
  .stat .v{font-size:22px;font-weight:600;margin-top:4px;}
  .strong{color:#3fb950;}
  .weak{color:#f85149;}
  .bars{display:flex;flex-direction:column;gap:10px;margin-top:10px;}
  .bar{display:flex;align-items:center;gap:12px;}
  .bar .lbl{width:200px;color:#8b949e;font-size:13px;}
  .bar .track{flex:1;height:14px;background:#0d1117;border:1px solid #30363d;border-radius:7px;overflow:hidden;}
  .bar .fill{height:100%;background:linear-gradient(90deg,#fbbf24,#f97316);}
  .bar .pct{width:80px;text-align:right;font-variant-numeric:tabular-nums;font-size:13px;}
  .legend{display:flex;gap:18px;margin-top:10px;font-size:12px;color:#8b949e;}
  .dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:middle;}
</style></head><body><div class="wrap">
  <h1>__TITLE__</h1>
  <div class="sub">Founder Brand 3D Coordinate · drag to rotate</div>

  <div class="card">
    <canvas id="cv"></canvas>
    <div class="legend">
      <span><span class="dot" style="background:#f97316"></span>X — Who You Are</span>
      <span><span class="dot" style="background:#22d3ee"></span>Y — Your Product</span>
      <span><span class="dot" style="background:#a78bfa"></span>Z — Industry Edge</span>
      <span><span class="dot" style="background:#ef4444"></span>Weak zone (r&lt;50)</span>
      <span><span class="dot" style="background:#fbbf24"></span>Content vector</span>
    </div>
    <div class="stats">
      <div class="stat"><div class="k">X</div><div class="v" style="color:#f97316">__X__</div></div>
      <div class="stat"><div class="k">Y</div><div class="v" style="color:#22d3ee">__Y__</div></div>
      <div class="stat"><div class="k">Z</div><div class="v" style="color:#a78bfa">__Z__</div></div>
      <div class="stat"><div class="k">Magnitude</div><div class="v" id="mag">__MAG__</div></div>
    </div>
  </div>

  <div class="card">
    <div style="font-weight:600;margin-bottom:6px;">Memory Completion</div>
    <div class="bars" id="bars"></div>
    <div style="margin-top:12px;color:#8b949e;font-size:12px;">Credibility (avg): <b id="cred" style="color:#e6edf3">__CRED__%</b></div>
  </div>
</div>
<script>
const X=__X__, Y=__Y__, Z=__Z__;
const PROGRESS=__PROGRESS_JSON__;
const mag=Math.sqrt(X*X+Y*Y+Z*Z);
document.getElementById('mag').textContent=mag.toFixed(1);
document.getElementById('mag').className=mag>=50?'strong':'weak';

const bars=document.getElementById('bars');
for(const k of ['x','y','z']){
  const d=PROGRESS[k]; const row=document.createElement('div'); row.className='bar';
  row.innerHTML=`<div class="lbl">${d.title}</div><div class="track"><div class="fill" style="width:${d.completion}%"></div></div><div class="pct">${d.completion.toFixed(2)}%</div>`;
  bars.appendChild(row);
}

const cv=document.getElementById('cv'); const ctx=cv.getContext('2d');
let W,H; function resize(){const r=cv.getBoundingClientRect(); cv.width=r.width*devicePixelRatio; cv.height=r.height*devicePixelRatio; W=cv.width; H=cv.height; ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0); draw();}
window.addEventListener('resize',resize);

let yaw=Math.PI/5, pitch=-Math.PI/7, drag=null;
cv.addEventListener('mousedown',e=>drag={x:e.clientX,y:e.clientY,yaw,pitch});
window.addEventListener('mouseup',()=>drag=null);
window.addEventListener('mousemove',e=>{if(!drag)return; yaw=drag.yaw+(e.clientX-drag.x)*0.01; pitch=Math.max(-Math.PI/2.2,Math.min(Math.PI/2.2,drag.pitch+(e.clientY-drag.y)*0.01)); draw();});

function project(p){
  const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
  let x=p[0]*cy - p[1]*sy;
  let z=p[0]*sy + p[1]*cy;
  let y=p[2]*cp - z*sp;
  z = p[2]*sp + z*cp;
  const f=600/(600+z*4);
  const r=cv.getBoundingClientRect();
  return [r.width/2 + x*2.4*f, r.height/2 - y*2.4*f, z];
}

function line(a,b,col,w=1){const A=project(a),B=project(b); ctx.strokeStyle=col; ctx.lineWidth=w; ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();}
function dot(p,col,r=6){const P=project(p); ctx.fillStyle=col; ctx.beginPath(); ctx.arc(P[0],P[1],r,0,Math.PI*2); ctx.fill();}

function draw(){
  const r=cv.getBoundingClientRect();
  ctx.clearRect(0,0,r.width,r.height);
  // grid floor
  for(let i=0;i<=10;i++){
    line([i*10,0,0],[i*10,100,0],'#1f2937');
    line([0,i*10,0],[100,i*10,0],'#1f2937');
  }
  // axes
  line([0,0,0],[100,0,0],'#f97316',2);
  line([0,0,0],[0,100,0],'#22d3ee',2);
  line([0,0,0],[0,0,100],'#a78bfa',2);

  // weak sphere octant
  const SEG=14;
  ctx.fillStyle='rgba(239,68,68,0.06)';
  ctx.strokeStyle='rgba(239,68,68,0.35)';
  ctx.lineWidth=0.6;
  for(let i=0;i<SEG;i++){
    for(let j=0;j<SEG;j++){
      const u1=i/SEG*Math.PI/2,u2=(i+1)/SEG*Math.PI/2;
      const v1=j/SEG*Math.PI/2,v2=(j+1)/SEG*Math.PI/2;
      const pts=[[u1,v1],[u2,v1],[u2,v2],[u1,v2]].map(([u,v])=>[50*Math.cos(u)*Math.sin(v),50*Math.sin(u)*Math.sin(v),50*Math.cos(v)]);
      const proj=pts.map(project);
      ctx.beginPath(); ctx.moveTo(proj[0][0],proj[0][1]);
      for(let k=1;k<4;k++) ctx.lineTo(proj[k][0],proj[k][1]);
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
  }

  // vector
  line([0,0,0],[X,Y,Z],'#fbbf24',3);
  // projections
  ctx.setLineDash([4,4]);
  line([X,Y,Z],[X,Y,0],'rgba(251,191,36,0.4)');
  line([X,Y,0],[X,0,0],'rgba(251,191,36,0.4)');
  line([X,Y,0],[0,Y,0],'rgba(251,191,36,0.4)');
  ctx.setLineDash([]);
  dot([X,Y,Z],'#fbbf24',7);

  // axis labels
  ctx.fillStyle='#f97316'; ctx.font='12px sans-serif';
  const lx=project([110,0,0]); ctx.fillText('X',lx[0],lx[1]);
  ctx.fillStyle='#22d3ee'; const ly=project([0,110,0]); ctx.fillText('Y',ly[0],ly[1]);
  ctx.fillStyle='#a78bfa'; const lz=project([0,0,110]); ctx.fillText('Z',lz[0],lz[1]);
}
resize();
</script></body></html>"""

def cmd_report(args):
    d = Path(args.dir).expanduser().resolve()
    progress = {}
    for axis, (fname, title) in AXES.items():
        p = d / fname
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        units = word_units(text)
        progress[axis] = {"title": title, "units": units, "completion": completion(units)}
    cred = sum(v["completion"] for v in progress.values()) / 3

    html = (REPORT_HTML
            .replace("__TITLE__", args.title)
            .replace("__X__", str(args.x))
            .replace("__Y__", str(args.y))
            .replace("__Z__", str(args.z))
            .replace("__MAG__", f"{math.sqrt(args.x**2+args.y**2+args.z**2):.1f}")
            .replace("__CRED__", f"{cred:.2f}")
            .replace("__PROGRESS_JSON__", json.dumps(progress, ensure_ascii=False)))

    out = Path(args.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"report written: {out}")
    print(f"open: file://{out}")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init"); p.add_argument("--dir", required=True); p.set_defaults(func=cmd_init)
    p = sub.add_parser("progress"); p.add_argument("--dir", required=True); p.add_argument("--json", action="store_true"); p.set_defaults(func=cmd_progress)
    p = sub.add_parser("append"); p.add_argument("--dir", required=True); p.add_argument("--axis", required=True, choices=["x","y","z"]); p.add_argument("--text", required=True); p.set_defaults(func=cmd_append)
    p = sub.add_parser("report"); p.add_argument("--dir", required=True); p.add_argument("--x", type=int, required=True); p.add_argument("--y", type=int, required=True); p.add_argument("--z", type=int, required=True); p.add_argument("--title", default="Content vector"); p.add_argument("--out", required=True); p.set_defaults(func=cmd_report)

    args = ap.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
