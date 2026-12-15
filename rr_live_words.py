"""Live Fusion word reveal: edit StyledText without rebuilding the animation."""
import re

LEGACY = re.compile(r"iif\(time < (-?\d+), [\d.]+, ")

def legacy_frames(expression):
    """Match only the toolkit's exact old Write On expression format."""
    expression = expression or ""
    match = list(LEGACY.finditer(expression))
    frames = [int(m[1]) for m in match]
    if not frames or not re.fullmatch(r"(?:iif\(time < -?\d+, [\d.]+, )+1\)+", expression):
        return None
    if expression.count(")") != len(frames) or frames != sorted(set(frames)):
        return None
    return frames

def live_expression(frames):
    if not frames or any(type(f) is not int for f in frames) or frames != sorted(set(frames)):
        raise ValueError("Expected distinct ascending composition frames.")
    anchors = ",".join(map(str, frames))
    return r''': local s = self.StyledText.Value; local anchors = {ANCHORS};
local ends = {}; local n = 0; local pos = 1;
while true do
  local a,b = string.find(s,"%S+",pos);
  if not a then break end;
  n = n+1; ends[n]=b; pos=b+1;
end;
if n==0 then return 0 end;
local c = 0; local m = #anchors;
for i=1,n do
  local u = n==1 and 1 or (1+(i-1)*(m-1)/(n-1));
  local lo = math.floor(u);
  local hi = math.min(lo+1,m);
  local onset = math.floor(anchors[lo] + (anchors[hi]-anchors[lo])*(u-lo)+0.5);
  if time < onset then break end;
  c=c+1;
end;
if c==0 then return 0 end;
if c==n then return 1 end;
local _,continuations=string.gsub(s,"[\128-\191]","");
local _,prefix=string.gsub(string.sub(s,1,ends[c]),"[\128-\191]","");
return (ends[c]-prefix+0.18)/(#s-continuations);'''.replace("ANCHORS", anchors).replace("\n"," ")

def end_input(node):
    return next(i for i in node.GetInputList().values() if i.GetAttrs()['INPS_ID']=='End')
