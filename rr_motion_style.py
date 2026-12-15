"""Build editable motion with built-in Fusion nodes, without using source-media paths."""
import argparse
import math

from rr_caption_style import resolve_project

STYLES = ("shake-slide", "push-in", "glare-out", "laser-out", "alpha-fade")

def window(span, rate, seconds, ending):
    """Return the local start and interval count for a clamped animation."""
    if type(span) is not int or span < 2 or not math.isfinite(rate) or rate <= 0:
        raise ValueError("An animation needs at least two source frames and a valid frame rate.")
    if not math.isfinite(seconds) or not 0.04 <= seconds <= 5:
        raise ValueError("Duration must be 0.04 to 5 seconds.")
    width = max(1, min(span - 1, round(seconds * rate)))
    return (span - 1 - width if ending else 0), width

def apply(item, style, seconds, strength, timeline_rate):
    if style not in STYLES or not math.isfinite(strength) or not 0 < strength <= 1:
        raise ValueError("Select a style and a strength above zero, up to one.")
    window(item.GetDuration(), timeline_rate, seconds, False)
    if item.GetFusionCompCount():
        raise ValueError("Clip already has Fusion work; no overwriting.")
    c = item.AddFusionComp()
    if not c:
        raise RuntimeError("Resolve did not create a Fusion composition.")
    src, dest = c.FindTool("MediaIn1"), c.FindTool("MediaOut1")
    attrs = c.GetAttrs()
    start = int(attrs["COMPN_RenderStart"])
    span = int(attrs["COMPN_RenderEnd"]) - start + 1
    rate = span / item.GetDuration() * timeline_rate
    offset, width = window(span, rate, seconds, style in ("glare-out", "laser-out", "alpha-fade"))
    step = f"max(0,min(1,(time-({start+offset}))/{width}))"
    def exp(node, port, value):
        getattr(node, port).SetExpression(value)
    def tool(kind):
        node = c.AddTool(kind)
        if not node:
            raise RuntimeError("Resolve did not add the built-in " + kind + " tool.")
        node.SetAttrs({"TOOLS_Name": "RR_" + style.replace("-", "_")})
        return node
    if style in ("shake-slide", "push-in"):
        effect = tool("Transform")
        assert effect.ConnectInput("Input", src)
        exp(effect, "Size", f"1+{.2*strength}*(1-{step})^2")
        if style == "shake-slide":
            turns = f"(time-({start}))*{max(1.1, 50/rate):.4f}"
            exp(effect, "Center", f"Point(0.5+{.11*strength}*(1-{step})*cos({turns}), 0.5+{.02*strength}*(1-{step})*sin({turns}*1.4))")
        else:
            exp(effect, "Angle", f"{-3*strength}*(1-{step})^2")
    else:
        effect = tool("Custom")
        assert effect.ConnectInput("Image1", src)
        exp(effect, "NumberIn1", step)
        effect.SetInput("NumberIn2", strength)
        if style == "glare-out":
            rgb = [f"{ch}1+(1-{ch}1)*n1*n1*n2*a1" for ch in "rgb"]
            alpha = "a1"
        elif style == "alpha-fade":
            rgb = [f"{ch}1*(1-n1*n2)" for ch in "rgb"]
            alpha = "a1*(1-n1*n2)"
        else:
            line = "max(0,1-abs(x+y*.33-(1.6*n1-.13))*38)*n2"
            rgb = [f"{ch}1*(1-n1)+{val}*{line}" for ch,val in zip("rgb", (.12,.51,.70))]
            alpha = f"max(a1*(1-n1),{line})"
        for ch, expr in zip(("Red","Green","Blue","Alpha"), (*rgb, alpha)):
            effect.SetInput(ch+"Expression", expr)
    assert dest.ConnectInput("Input", effect)
    return c

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("style", choices=STYLES)
    cli.add_argument("--duration", type=float, default=.3, help="Length in seconds; clamped to the clip.")
    cli.add_argument("--strength", type=float, default=.65)
    cli.add_argument("--track", type=int, default=1)
    cli.add_argument("--start", required=True, type=int, help="Timeline-relative clip start from caption script --inspect.")
    cli.add_argument("--copy-name", required=True)
    args = cli.parse_args()
    pm,p,t = resolve_project()
    if p.IsRenderingInProgress() or not args.copy_name.strip() or args.track<1 or args.track>t.GetTrackCount("video"):
        cli.error("Resolve must be idle, with a valid track and new copy name.")
    def item(t):
        found=[x for x in t.GetItemListInTrack("video",args.track) or [] if x.GetStart()-t.GetStartFrame()==args.start and x.GetClipEnabled()]
        if len(found)!=1 or found[0].GetFusionCompCount():
            cli.error("Expected one enabled, uncomposited clip at the supplied start.")
        return found[0]
    rate=float(t.GetSetting("timelineFrameRate"))
    window(item(t).GetDuration(),rate,args.duration,False)
    if not math.isfinite(args.strength) or not 0 < args.strength <= 1:
        cli.error("Strength must be above 0 and at most 1.")
    if any(p.GetTimelineByIndex(i).GetName()==args.copy_name for i in range(1,p.GetTimelineCount()+1)):
        cli.error("A timeline with that copy name already exists.")
    u=t.DuplicateTimeline(args.copy_name)
    if not u or not p.SetCurrentTimeline(u):
        raise RuntimeError("Could not activate the timeline copy.")
    try:
        apply(item(u),args.style,args.duration,args.strength,rate)
        if not pm.SaveProject():
            raise RuntimeError("Resolve did not confirm the save.")
    except Exception:
        p.SetCurrentTimeline(t)
        raise
    print(u.GetName(),u.GetUniqueId())

if __name__ == "__main__":
    main()
