-- RR Caption Editor: edit a live Word Sync line without leaving the Edit page.
-- Only owned Word Sync expressions are eligible; no subtitle track changes.
local resolve = Resolve()
local fusion = resolve:Fusion()
local pm = resolve:GetProjectManager()
local ui = fusion.UIManager
local disp = bmd.UIDispatcher(ui)
local win = disp:AddWindow({ID="RRCaptionEditor", WindowTitle="RR Caption Editor", Geometry={150,150,670,235}},
    ui:VGroup{
        ui:Label{ID="Context", Text="Animated captions"},
        ui:ComboBox{ID="Lines"},
        ui:LineEdit{ID="Caption", PlaceholderText="Edit the caption"},
        ui:Label{ID="Status", Text=""},
        ui:HGroup{ui:Button{ID="Refresh",Text="Refresh at playhead"},ui:Button{ID="Apply",Text="Apply caption"},ui:Button{ID="Done",Text="Close"}},
    })
local form=win:GetItems()
local entries, ctx, updating = {}, nil, false

local function context()
    local p = pm:GetCurrentProject()
    local t = p and p:GetCurrentTimeline()
    if not t then return nil end
    return {p=p,t=t,id=t:GetUniqueId()}
end

local function timebase(tc, rate)
    local h,m,s,sep,f = tc:match("^(%d+):(%d+):(%d+)([:;])(%d+)$")
    if not h then return nil end
    h,m,s,f=tonumber(h),tonumber(m),tonumber(s),tonumber(f)
    local fps=math.floor(rate+.5)
    local frame=((h*60+m)*60+s)*fps+f
    if sep==";" then
        local minutes=h*60+m
        frame=frame-(minutes-math.floor(minutes/10))*math.floor(fps/15+.5)
    end
    return frame
end

local function endInput(node)
    for _,i in pairs(node:GetInputList() or {}) do
        if i:GetAttrs().INPS_ID=="End" then return i end
    end
end

local ss = [==[: local s = self.StyledText.Value; local anchors = {ANCHORS}; local ends = {}; local n = 0; local pos = 1; while true do   local a,b = string.find(s,"%S+",pos);   if not a then break end;   n = n+1; ends[n]=b; pos=b+1; end; if n==0 then return 0 end; local c = 0; local m = #anchors; for i=1,n do   local u = n==1 and 1 or (1+(i-1)*(m-1)/(n-1));   local lo = math.floor(u);   local hi = math.min(lo+1,m);   local onset = math.floor(anchors[lo] + (anchors[hi]-anchors[lo])*(u-lo)+0.5);   if time < onset then break end;   c=c+1; end; if c==0 then return 0 end; if c==n then return 1 end; local _,continuations=string.gsub(s,"[\128-\191]",""); local _,prefix=string.gsub(string.sub(s,1,ends[c]),"[\128-\191]",""); return (ends[c]-prefix+0.18)/(#s-continuations);]==]

local function knownFrames(expr)
    if not expr or expr=="" then return nil end
    local body=expr:match("^: local s = self%.StyledText%.Value; local anchors = {([%d,%-]+)};")
    local frames={}
    if body then
        for n in body:gmatch("%-?%d+") do frames[#frames+1]=tonumber(n) end
        if #frames==0 or expr~=ss:gsub("ANCHORS",body) then return nil end
        return frames, true
    end
    local remaining=expr
    while true do
        local f, tail=remaining:match("^iif%(time < (%-?%d+), [%d%.]+, (.+)$")
        if not f then break end
        frames[#frames+1]=tonumber(f)
        remaining=tail
    end
    if #frames==0 or remaining~="1"..string.rep(")",#frames) then return nil end
    for n in expr:gmatch("iif%(time < %-?%d+, ([%d%.]+), ") do
        local v=tonumber(n); if not v or v<0 or v>1 then return nil end
    end
    for i=2,#frames do if frames[i]<=frames[i-1] then return nil end end
    return frames, false
end

local function safeText(node)
    for _,i in pairs(node:GetInputList() or {}) do
        if i:GetAttrs().INPS_ID=="StyledText" then
            return not i:GetConnectedOutput() and not i:GetExpression()
        end
    end
    return false
end

local function scan(t)
    local out={}
    local selected={}
    for _,x in ipairs(t:GetSelectedClips() or {}) do selected[x:GetUniqueId()]=true end
    for v=1,t:GetTrackCount("video") do
        if t:GetIsTrackEnabled("video",v) and not t:GetIsTrackLocked("video",v) then
            for _,x in ipairs(t:GetItemListInTrack("video",v) or {}) do
                if x:GetClipEnabled() then
                    for k=1,x:GetFusionCompCount() do
                        local c=x:GetFusionCompByIndex(k)
                        if c then
                            local a=c:GetAttrs()
                            local span=tonumber(a.COMPN_RenderEnd)-tonumber(a.COMPN_RenderStart)+1
                            for _,n in pairs(c:GetToolList(false,"TextPlus") or {}) do
                                local name=n:GetAttrs().TOOLS_Name or ""
                                if name:match("^RR_Dialogue_") or name=="RR_WordSync_Dialogue" or name=="RR_Caption_Words" then
                                    local e=endInput(n)
                                    local expr=e and e:GetExpression()
                                    local frames, live=knownFrames(expr)
                                    local caption=n:GetInput("StyledText")
                                    if frames and type(caption)=="string" and caption:find("%S") and safeText(n) and span>0 then
                                        local offset=math.floor((frames[1]-a.COMPN_RenderStart)*x:GetDuration()/span+.5)
                                        out[#out+1]={x=x,c=c,n=n,e=e,frames=frames,expr=expr,live=live,caption=caption,
                                            track=v,at=x:GetStart()+offset,selected=selected[x:GetUniqueId()]}
                                    end
                                end
                            end
                        end
                    end
                end
            end
        end
    end
    table.sort(out,function(a,b) return a.at<b.at or a.at==b.at and a.track<b.track end)
    return out
end

local function choose()
    if updating then return end
    local l=entries[form.Lines.CurrentIndex+1]
    form.Caption.Text=l and l.caption or ""
    form.Apply.Enabled=l~=nil
    if l then
        form.Status.Text="Click Apply caption. Spelling changes keep the original timing."
        form.Caption:SetFocus()
    end
end

local function refresh()
    updating=true
    ctx=context()
    form.Lines:Clear()
    entries={}
    form.Apply.Enabled=false
    form.Caption.Text=""
    if not ctx then form.Context.Text="Open a Resolve timeline."; updating=false; return end
    form.Context.Text=ctx.t:GetName()
    local ok,result=pcall(scan,ctx.t)
    if not ok then form.Status.Text="Could not read captions: "..tostring(result); updating=false; return end
    entries=result
    local rate=tonumber(ctx.t:GetSetting("timelineFrameRate"))
    local origin=ctx.t:GetStartFrame()
    local start=timebase(ctx.t:GetStartTimecode(),rate)
    local tc=timebase(ctx.t:GetCurrentTimecode(),rate)
    local play=start and tc and origin+tc-start or origin
    local best,score=nil,math.huge
    for i,l in ipairs(entries) do
        local seconds=math.floor(math.max(0,l.at-origin)/rate)
        form.Lines:AddItem(string.format("%02d:%02d  %s",math.floor(seconds/60),seconds%60,l.caption))
        local d=math.abs(l.at-play)+(l.selected and 0 or 10000000)+(l.at>play and 30 or 0)
        if d<score then best,score=i,d end
    end
    form.Lines.CurrentIndex=(best or 0)-1
    updating=false
    if best then choose() else form.Status.Text="No editable RR Word Sync captions on unlocked video tracks." end
end

local function apply()
    local l=entries[form.Lines.CurrentIndex+1]
    local current=context()
    if not l or not current or current.id~=ctx.id or current.p:IsRenderingInProgress() then
        form.Status.Text="Timeline changed or rendering. Refresh before editing."; return
    end
    if current.t:GetIsTrackLocked("video",l.track) or not current.t:GetIsTrackEnabled("video",l.track) then
        form.Status.Text="The caption track is locked or disabled."; return
    end
    if l.n:GetInput("StyledText")~=l.caption or l.e:GetExpression()~=l.expr or not safeText(l.n) then
        form.Status.Text="Caption changed since this panel loaded. Refresh first."; return
    end
    local revised=form.Caption.Text
    if not revised or not revised:find("%S") then form.Status.Text="Enter a caption."; return end
    if revised==l.caption then form.Status.Text="No changes."; return end
    if #revised>600 then form.Status.Text="Keep this caption below 600 bytes."; return end
    local newExpr=l.live and l.expr or ss:gsub("ANCHORS",table.concat(l.frames,","))
    local old=l.caption
    l.c:StartUndo("Edit animated caption")
    local ok,message=pcall(function()
        if not l.live then l.e:SetExpression(newExpr) end
        l.n:SetInput("StyledText",revised)
        assert(l.n:GetInput("StyledText")==revised,"Resolve did not retain the new text.")
        assert(l.e:GetExpression()==newExpr,"Reveal expression changed unexpectedly.")
        assert(tonumber(l.n:GetInput("End",l.frames[1]-1))==0 and tonumber(l.n:GetInput("End",l.frames[#l.frames]))==1,"Reveal did not evaluate.")
    end)
    if not ok then
        l.n:SetInput("StyledText",old)
        if not l.live then l.e:SetExpression(l.expr) end
        l.c:EndUndo(false)
        form.Status.Text=tostring(message)
        return
    end
    l.c:EndUndo(true)
    local function count(s) local _,n=s:gsub("%S+",""); return n end
    local changedCount=count(old)~=count(revised)
    local selected=form.Lines.CurrentIndex
    updating=true
    l.caption,l.expr,l.live=revised,newExpr,true
    form.Lines:Clear()
    local rate=tonumber(ctx.t:GetSetting("timelineFrameRate"))
    for _,a in ipairs(entries) do
        local sec=math.floor(math.max(0,a.at-ctx.t:GetStartFrame())/rate)
        form.Lines:AddItem(string.format("%02d:%02d  %s",math.floor(sec/60),sec%60,a.caption))
    end
    form.Lines.CurrentIndex=selected
    updating=false
    form.Status.Text=changedCount and "Applied. Word count changed, so check sync against the audio." or "Applied. Original word timing kept."
end

function win.On.Lines.CurrentIndexChanged(ev) choose() end
function win.On.Refresh.Clicked(ev) refresh() end
function win.On.Apply.Clicked(ev) apply() end
function win.On.Caption.ReturnPressed(ev) apply() end
function win.On.Done.Clicked(ev) disp:ExitLoop() end
function win.On.RRCaptionEditor.Close(ev) disp:ExitLoop() end
refresh()
win:Show()
form.Caption:SetFocus()
disp:RunLoop()
win:Hide()
