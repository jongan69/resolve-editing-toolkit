"""Build editable, media-path-free Resolve caption effects on a fresh video clip."""
import argparse, importlib, json, math, os, re, sys
from pathlib import Path

def plan(text, frames):
    if not isinstance(text,str) or not text.strip() or len(text)>150: raise ValueError("Use one visible line or short phrase (max 150 characters).")
    words = list(re.finditer(r"\S+", text))
    if not isinstance(frames,list) or any(type(f) is not int for f in frames) or len(words)!=len(frames) or frames!=sorted(set(frames)) or frames[0]<0:
        raise ValueError("Supply one distinct ascending nonnegative clip-local timeline frame per word.")
    output="1"
    values=[0]+[(m.end()+0.18)/len(text) for m in words[:-1]]
    for f,v in reversed(list(zip(frames,values))): output=f"iif(time < {f}, {v:.8f}, {output})"
    return output

def composition_frames(frames, timeline_span, comp_span):
    if min(timeline_span,comp_span)<1: raise ValueError("Invalid clip duration.")
    local=[(f*comp_span+timeline_span-1)//timeline_span for f in frames]
    if len(set(local))!=len(local) or local[-1]>=comp_span-1:
        raise ValueError("Word timings collide or have no final hold at the source frame rate.")
    return local

def apply(item, text, frames, style="inverse", size=.06, x=.5, y=.72, font="Arial", weight="Bold"):
    expr=plan(text,frames)
    if style not in ('inverse','clean') or not all(math.isfinite(n) and lo<=n<=hi for n,lo,hi in ((size,.025,.14),(x,.1,.9),(y,.1,.9))): raise ValueError("Invalid caption style, size or safe-area position.")
    if item.GetFusionCompCount(): raise ValueError("Clip already has Fusion work. Use a fresh duplicate or preserve its graph manually.")
    if frames[-1]>=item.GetDuration()-1: raise ValueError("Last word must appear within clip with room to hold.")
    c=item.AddFusionComp()
    if not c: raise RuntimeError("Resolve could not create a Fusion comp.")
    mi,mo=c.FindTool('MediaIn1'),c.FindTool('MediaOut1')
    assert mi and mo
    attrs=c.GetAttrs()
    start=int(attrs['COMPN_RenderStart'])
    local=composition_frames(frames,int(item.GetDuration()),int(attrs['COMPN_RenderEnd'])-start+1)
    t=c.AddTool('TextPlus',1,2)
    assert t
    t.SetAttrs({'TOOLS_Name':'RR_Caption_Words'})
    for k,v in dict(StyledText=text,Font=font,Style=weight,Size=size,Center={1:x,2:y},UseFrameFormatSettings=1).items(): t.SetInput(k,v)
    offset_frames=[start+f for f in local]
    end=next(i for i in t.GetInputList().values() if i.GetAttrs()['INPS_ID']=='End')
    end.SetExpression(plan(text,offset_frames) if min(offset_frames)>=0 else shift_expression(plan(text,local),start))
    assert float(t.GetInput('End',offset_frames[0]-1))==0 and float(t.GetInput('End',offset_frames[-1]))==1
    if style=='inverse':
        effect=c.AddTool('Custom',2,1)
        effect.SetAttrs({'TOOLS_Name':'RR_Invert_In_Glyphs'})
        effect.ConnectInput('Image1',mi); effect.ConnectInput('Image2',t)
        for ch,label in zip('rgb',('Red','Green','Blue')):
            effect.SetInput(label+'Expression',f'{ch}1 * (1 - a2) + (1 - {ch}1) * a2')
        effect.SetInput('AlphaExpression','a1')
    else:
        t.SetInput('Green1',.956); t.SetInput('Blue1',.854)
        effect=c.AddTool('Merge',2,1)
        effect.SetAttrs({'TOOLS_Name':'RR_Overlay_Words'})
        effect.ConnectInput('Background',mi); effect.ConnectInput('Foreground',t)
    mo.ConnectInput('Input',effect)
    assert mo.FindMainInput(1).GetConnectedOutput()
    return c

def shift_expression(expr,n):
    return re.sub(r'time < (\d+)',lambda m:f'time < {int(m[1])+n}',expr)

def resolve_project():
    override = os.environ.get("RESOLVE_SCRIPT_API")
    roots = [Path(override)] if override else []
    if sys.platform == "darwin":
        roots.append(Path("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"))
    elif sys.platform == "win32":
        roots.append(Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting")
    else:
        roots.append(Path("/opt/resolve/Developer/Scripting"))
    for root in roots:
        for candidate in (root / "Modules", root):
            if (candidate / "DaVinciResolveScript.py").is_file():
                sys.path.insert(0, str(candidate))
    try:
        ds = importlib.import_module("DaVinciResolveScript")
    except (ImportError, OSError) as exc:
        raise SystemExit("Resolve scripting module not found. Use Resolve Studio and set RESOLVE_SCRIPT_API to its Developer/Scripting directory if needed.") from exc
    r = ds.scriptapp("Resolve")
    if not r:
        raise SystemExit("Open Resolve Studio and enable local external scripting in Preferences.")
    pm = r.GetProjectManager()
    p = pm.GetCurrentProject()
    if not p or not p.GetCurrentTimeline():
        raise SystemExit("Open a timeline in Resolve first.")
    return pm, p, p.GetCurrentTimeline()

def inspect_timeline():
    _, _, t = resolve_project()
    print("timeline_id:", t.GetUniqueId())
    origin = t.GetStartFrame()
    print("Timeline start:", t.GetStartTimecode(), "| frame rate:", t.GetSetting("timelineFrameRate"))
    for n in range(1, t.GetTrackCount("video") + 1):
        for x in t.GetItemListInTrack("video", n) or []:
            if x.GetClipEnabled():
                print(f"track={n} clip_start={x.GetStart()-origin} frames={x.GetDuration()} fusion={x.GetFusionCompCount()} {x.GetName()}")

def validate(data):
    if not isinstance(data, dict) or not {"timeline_id","copy_name","track","clip_start","text","frames"} <= data.keys():
        raise ValueError("Plan is missing a required field; see examples/featured-line.json.")
    if any(not isinstance(data[k], str) or not data[k].strip() for k in ("timeline_id","copy_name")):
        raise ValueError("timeline_id and copy_name must be nonempty strings.")
    if type(data["track"]) is not int or data["track"] < 1 or type(data["clip_start"]) is not int or data["clip_start"] < 0:
        raise ValueError("track is one-based; clip_start is a nonnegative timeline-relative frame.")
    looks = data.get("look", {})
    if not isinstance(looks, dict) or set(looks) - {"style","size","x","y","font","weight"}:
        raise ValueError("Unknown look fields.")
    if looks.get("style", "inverse") not in ("clean", "inverse") or not all(
        type(looks.get(k, default)) in (float, int) and lo <= looks.get(k, default) <= hi
        for k, default, lo, hi in (("size",.06,.025,.14),("x",.5,.1,.9),("y",.72,.1,.9))
    ) or any(not isinstance(looks[k],str) or not looks[k].strip() for k in ("font","weight") if k in looks):
        raise ValueError("Invalid look; see example and README.")
    return plan(data["text"], data["frames"])

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--apply-to-duplicate',action='store_true',help='Without this flag, validate only. With it, duplicates active timeline, then changes only the exact requested video clip on the copy.')
    cli.add_argument('--inspect',action='store_true',help='Read the active timeline ID and clip-local placement information without editing.')
    cli.add_argument('plan',type=Path,nargs='?')
    args=cli.parse_args()
    if args.inspect:
        if args.apply_to_duplicate or args.plan:
            cli.error("--inspect is a standalone, read-only operation")
        return inspect_timeline()
    if not args.plan:
        cli.error("provide a plan JSON, or use --inspect")
    try:
        data=json.loads(args.plan.read_text(encoding="utf-8"))
        validate(data)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
    if not args.apply_to_duplicate:
        print('Plan parsed; no Resolve changes.'); return
    pm, p, source = resolve_project()
    if source.GetUniqueId()!=data['timeline_id'] or p.IsRenderingInProgress():
        raise SystemExit('Active timeline ID mismatch or render in progress; no changes made.')
    def match(t):
        xs=[x for x in t.GetItemListInTrack('video',data['track']) or [] if x.GetStart()-t.GetStartFrame()==data['clip_start'] and x.GetClipEnabled()]
        if len(xs)!=1: raise ValueError('Expected exactly one enabled clip at the reviewed timeline start frame.')
        return xs[0]
    item=match(source)
    if item.GetFusionCompCount(): raise ValueError('Original clip already has Fusion work. No changes made.')
    if any(p.GetTimelineByIndex(i).GetName()==data['copy_name'] for i in range(1,p.GetTimelineCount()+1)):
        raise ValueError('Working copy name exists. No changes made.')
    duplicate=source.DuplicateTimeline(data['copy_name'])
    if not duplicate:
        raise RuntimeError("Resolve could not duplicate the timeline.")
    try:
        if not p.SetCurrentTimeline(duplicate):
            raise RuntimeError('Resolve could not activate the working copy.')
        apply(match(duplicate),data['text'],data['frames'],**data.get('look',{}))
        if not pm.SaveProject():
            raise RuntimeError('Resolve did not confirm saving the working copy.')
    except Exception:
        p.SetCurrentTimeline(source)
        raise
    print(data['copy_name'],duplicate.GetUniqueId())

if __name__=='__main__': main()
