#!/usr/bin/env python3
"""v2 reel renderer: short punchy beats, bold type, original animated bg + original music.
usage: render_v2.py <post_dir> [workdir_with_bg_and_music]"""
import json,re,sys,pathlib,subprocess,shutil
from playwright.sync_api import sync_playwright
FPS=24; W,H=720,1280
HERE=pathlib.Path(__file__).resolve().parent
ASSETS=HERE/"assets"            # bg_<name>.mp4 + music_<name>.m4a
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import scenes as SC
TAG=re.compile(r"<[^>]+>")
def beat_html(b,first):
    out=[]
    if b.get("kicker"): out.append(f'<div class="kicker">{b["kicker"]}</div>')
    cls=b.get("k","line")
    out.append(f'<div class="{cls}">{b["t"]}</div>')
    if b.get("handle"): out.append(f'<div class="handle2">AstroReeti &nbsp;·&nbsp; {b["handle"]}</div>')
    if b.get("sm"): out.append(f'<div class="sm">{b["sm"]}</div>')
    if b.get("qr"):
        qr=(HERE.parent/"assets"/"qr_playstore.png").resolve()
        out.append(f'<div class="qrb"><div class="badge"><svg width="34" height="34" viewBox="0 0 34 34" fill="none"><circle cx="17" cy="17" r="16" stroke="#FFD470" stroke-width="1.8"/><path d="M13 9.5 L25 17 L13 24.5 Z" fill="#FFD470"/></svg><span>GET IT ON<br><b>Google Play</b></span></div><img src="file://{qr}"><div class="qc">SCAN TO INSTALL &middot; ASTROREETI</div></div>')
    if b.get("chip"): out.append(f'<div class="chip">{b["chip"]}</div>')
    return "".join(out)
SPEC_V2={}
def secs(b,first):
    words=len(TAG.sub(" "," ".join(str(b.get(k,"")) for k in ("kicker","t","sm","chip"))).split())
    return (4.0 if b.get('cta') else max(3.0, min(5.0, words/3.0+0.9))) if 'scene' in SPEC_V2 else max(2.2 if not first else 2.4, min(5.2, words/2.7+1.0))
def main(post):
    post=pathlib.Path(post); spec=json.loads((post/"spec.json").read_text())
    v2=spec["v2"]; SPEC_V2.clear(); SPEC_V2.update(v2); beats=v2["beats"]; bgname=v2.get("bg","indigo")
    durs=[secs(b,i==0) for i,b in enumerate(beats)]
    total=sum(durs)
    assert 12<=total<=50, f"total {total:.1f}s out of range"
    for b in beats:
        if b.get("kicker"): pass
    payload=[{"html":beat_html(b,i==0),"ms":int(durs[i]*1000),"kicker":bool(b.get("kicker")),"cta":bool(b.get("cta"))} for i,b in enumerate(beats)]
    tpl=(HERE/"template_v2.html").read_text().replace("__FONTDIR__",str((HERE.parent/"fonts").resolve())).replace("__BEATS__",json.dumps(payload)).replace("__SCENE__",json.dumps(SC.S.get(v2.get("scene",""),"")))
    hf=post/"_v2.html"; hf.write_text(tpl); fr=post/"_frames"; fr.mkdir(exist_ok=True)
    n=int(round(total*FPS))
    with sync_playwright() as p:
        br=p.chromium.launch(); pg=br.new_page(viewport={"width":W,"height":H}); pg.goto(f"file://{hf.resolve()}")
        pg.wait_for_timeout(400)
        for f in range(n):
            pg.evaluate(f"window.renderAtTime({f*1000/FPS})")
            pg.screenshot(path=str(fr/f"f{f:05d}.png"),omit_background=True)
        br.close()
    out=post/"reel.mp4"
    subprocess.run(["ffmpeg","-y","-stream_loop","-1","-i",str(ASSETS/f"bg_{bgname}.mp4"),"-framerate",str(FPS),"-i",str(fr/"f%05d.png"),
      "-stream_loop","-1","-i",str(ASSETS/f"music_{bgname}.m4a"),
      "-filter_complex",f"[0:v][1:v]overlay=0:0:shortest=1[v];[2:a]afade=t=out:st={total-1.2:.2f}:d=1.2[a]",
      "-map","[v]","-map","[a]","-t",f"{total:.2f}","-r",str(FPS),"-c:v","libx264","-profile:v","high","-pix_fmt","yuv420p",
      "-preset","medium","-crf","21","-c:a","aac","-b:a","128k","-movflags","+faststart",str(out)],check=True,capture_output=True)
    shutil.rmtree(fr,ignore_errors=True); hf.unlink(missing_ok=True)
    cover=post/"cover.jpg"; ct=min(durs[0]-0.2,2.2)
    subprocess.run(["ffmpeg","-y","-ss",f"{ct:.2f}","-i",str(out),"-frames:v","1","-q:v","2",str(cover)],check=True,capture_output=True)
    subprocess.run(["ffmpeg","-y","-i",str(cover),"-filter_complex","color=c=0x1a1030:s=1280x720[bg];[0:v]scale=-1:700[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2","-frames:v","1","-q:v","2",str(post/"yt_thumb.jpg")],check=True,capture_output=True)
    print(post.name,f"{total:.1f}s",out.stat().st_size//1024,"KB")
if __name__=="__main__": main(sys.argv[1])
