-- Mini AtlasLoot Compact 창에 [보스] [퀘스트] 탭을 붙인다. 퀘스트 탭에서는 가운데 칸 = 퀘스트, 오른쪽 칸 = 퀘스트 내용
-- Compact 의 칸(c2, c3)은 숨기기만 하고 그 자리에 우리 칸(q2, q3)을 겹친다.
local ADDON, ns = ...
local L, Q, M = ns.L, ns.Q, ns.Compact
local PREFIX = "|cffffd100Mini AtlasLoot Compact|r "

if type(M) ~= "table" or not (M.UI and M.Data and M.SelectTab and M.SelectDungeon and M.GoTo
	and M.SelectBoss and M.ItemSearch and M.EndItemSearch and M.CancelItemSearch and M.IsItemSearching) then
	local f = CreateFrame("Frame")
	f:RegisterEvent("PLAYER_LOGIN")
	f:SetScript("OnEvent", function() print(PREFIX..L.OLD) end)
	return
end

local UI, C = M.UI, M.UI.C
local format, ipairs, type = string.format, ipairs, type
local GetItemInfo = (C_Item and C_Item.GetItemInfo) or _G.GetItemInfo
local GetItemIcon = (C_Item and C_Item.GetItemIconByID) or _G.GetItemIcon
local RequestItem = C_Item and C_Item.RequestLoadItemDataByID

local db = {} -- mode = "boss" | "quest", allClass = 모든 직업의 퀘스트 보기, names = 게임에 물어 받은 이름 (ADDON_LOADED 때 저장된 표로)
local frame, q2, q3, crumb, bossTab, questTab, mineButton, allButton, questList, detail, measure
local dungeon          -- Compact 왼쪽에서 고른 던전 키
local quest, questAs   -- 고른 대표 퀘스트, 어느 직업으로 보는가 (nil = 나)
local open, current = {}, nil -- 펼친 연퀘 단계 { [번호] = true }, 지금 할 단계
local restoring = false -- Compact 가 탭을 열며 지난 선택을 되돌리는 중
local dirty = false
local askedItems = {}

local ICON = {
	done = "Interface\\RaidFrame\\ReadyCheck-Ready",          -- 초록 체크
	ready = "Interface\\GossipFrame\\ActiveQuestIcon",        -- 노란 물음표
	active = "Interface\\RaidFrame\\ReadyCheck-Waiting",      -- 진행 중
	none = "Interface\\GossipFrame\\AvailableQuestIcon",      -- 느낌표
}
local COLOR = {
	done = { 0.50, 0.65, 0.50 }, ready = { 0.40, 1.00, 0.40 }, active = { 1.00, 0.82, 0.00 }, none = { 0.93, 0.93, 0.93 },
}

local function Header(row)
	row.head = UI.Text(row, 11, C.header)
	row.head:SetPoint("LEFT", 6, 0)
	row.headLine = UI.Solid(row, "ARTWORK", C.line)
	row.headLine:SetHeight(1)
	row.headLine:SetPoint("LEFT", row.head, "RIGHT", 6, 0)
	row.headLine:SetPoint("RIGHT", row, "RIGHT", -4, 0)
end
local function SetShown(region, on) if on then region:Show() else region:Hide() end end
local function Color(fs, c) fs:SetTextColor(c[1], c[2], c[3]) end

-- ---------------------------------------------------------------------------
-- 가운데: 퀘스트 목록 (상태 아이콘, 이름, 연퀘 진행)
-- ---------------------------------------------------------------------------
local function QuestTooltip(self)
	local d = self.data
	if not d or d.header then return end
	local q, p = ns.Quests[d.id], d.progress
	GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
	GameTooltip:AddLine(d.name, C.gold[1], C.gold[2], C.gold[3])
	if q.n ~= d.name then GameTooltip:AddLine(q.n, 0.6, 0.6, 0.6) end
	local c = COLOR[p.state]
	GameTooltip:AddLine(d.closed and L.CLOSED_INFO or L.STATE[p.state], c[1], c[2], c[3])
	if q.m and q.m > 0 then GameTooltip:AddLine(format(L.MIN_LEVEL, q.m), 1, 1, 1) end
	if p.total > 1 then
		GameTooltip:AddLine(format(L.CHAIN, p.done, p.total), 1, 1, 1)
		for _, i in ipairs(p.state ~= "done" and p.chain or {}) do -- 함께 할 수 있는 단계가 여러 개면 모두
			if p.open[i] or p.states[i] == "active" or p.states[i] == "ready" then GameTooltip:AddLine(format(L.NEXT, Q.Name(i)), 0.8, 0.8, 0.8) end
		end
	end
	GameTooltip:Show()
end

local function CreateQuestRow(row)
	UI.RowBase(row)
	Header(row)
	row.icon = row:CreateTexture(nil, "OVERLAY")
	row.icon:SetSize(14, 14)
	row.icon:SetPoint("LEFT", 6, 0)
	row.right = UI.Text(row, 10, C.sub, "RIGHT")
	row.right:SetPoint("RIGHT", -4, 0)
	row.name = UI.Text(row, 12, C.text)
	row.name:SetPoint("LEFT", 25, 0)
	row.name:SetPoint("RIGHT", row, "RIGHT", -36, 0)
	row.OnEnterExtra = QuestTooltip
	row:SetScript("OnClick", function(self)
		if self.data and not self.data.header then ns.SelectQuest(self.data.id, self.data.as) end
	end)
end

local function UpdateQuestRow(row, d)
	local head = d.header and true or false
	SetShown(row.head, head) SetShown(row.headLine, head)
	SetShown(row.icon, not head) SetShown(row.name, not head) SetShown(row.right, not head)
	if head then
		row.head:SetText(d.text)
		UI.SetSelected(row, false)
		return
	end
	local p = d.progress
	row.icon:SetTexture(ICON[p.state])
	row.name:SetText(d.name)
	Color(row.name, d.closed and C.sub or COLOR[p.state])
	row.right:SetText(d.closed and L.CLOSED or p.total > 1 and (p.done.."/"..p.total) or "")
	UI.SetSelected(row, d.id == quest and d.as == questAs)
end

-- ---------------------------------------------------------------------------
-- 오른쪽: 퀘스트 내용. 한 줄짜리 줄들의 목록 (kind: title, header, step, place, text, item)
-- ---------------------------------------------------------------------------
local ROW_H = 20
local TEXT_X = 62

-- 긴 글을 칸 너비에 맞게 줄로 나눈다
local function Wrap(text, width)
	local lines, line = {}, ""
	for word in text:gmatch("%S+") do
		local try = line == "" and word or (line.." "..word)
		measure:SetText(try)
		if line ~= "" and (measure:GetStringWidth() or 0) > width then
			lines[#lines + 1] = line
			line = word
		else
			line = try
		end
	end
	if line ~= "" then lines[#lines + 1] = line end
	return lines
end

local function ItemText(id)
	local name, _, quality, _, _, itemType, subType, _, equipLoc, texture = GetItemInfo(id)
	if not name then
		if not askedItems[id] then
			askedItems[id] = true
			if RequestItem then RequestItem(id) end
		end
		return nil, GetItemIcon and GetItemIcon(id)
	end
	local sub = {}
	local slot = equipLoc and equipLoc ~= "" and M.SLOT and M.SLOT[equipLoc]
	if slot then sub[1] = slot end
	local kind = subType and subType ~= "" and subType or itemType
	kind = kind and (M.SUBTYPE and M.SUBTYPE[kind] or kind)
	if kind and kind ~= slot then sub[#sub + 1] = kind end
	return name, texture, ITEM_QUALITY_COLORS and ITEM_QUALITY_COLORS[quality or 1], table.concat(sub, " · ")
end

local function DetailTooltip(self)
	local d = self.data
	if not d then return end
	if d.item then
		GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
		GameTooltip:SetItemByID(d.item)
	elseif d.place and d.place.x then
		GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
		GameTooltip:AddLine(d.place.text, 1, 1, 1)
		GameTooltip:AddLine(L.MAP_TT)
	elseif d.kind == "step" then
		GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
		local name, en = Q.Name(d.id), ns.Quests[d.id].n
		GameTooltip:AddLine(name, C.gold[1], C.gold[2], C.gold[3])
		if en ~= name then GameTooltip:AddLine(en, 0.6, 0.6, 0.6) end
		local c = COLOR[d.state]
		GameTooltip:AddLine(L.STATE[d.state], c[1], c[2], c[3])
		GameTooltip:AddLine(L.STEP_TT)
	else
		return
	end
	GameTooltip:Show()
end

-- 지도가 열려 있는 동안 이 창을 지도 바로 아래 층에 둔다 (창이 원래 지도보다 위라서 지도를 가린다). 지도를 닫으면 되돌린다
local STRATA = { "BACKGROUND", "LOW", "MEDIUM", "HIGH", "DIALOG" }
local home, hooked -- 창의 원래 층
local function BackUp()
	if home then frame:SetFrameStrata(home) home = nil end
end
function ns.UnderMap()
	local map = _G.WorldMapFrame
	if not (map and map.GetFrameStrata and frame.GetFrameStrata) then return end
	local at = {}
	for n, s in ipairs(STRATA) do at[s] = n end
	local m, f = at[map:GetFrameStrata()], at[frame:GetFrameStrata()]
	if not m or not f or f < m or m < 2 then return end
	home = home or frame:GetFrameStrata()
	frame:SetFrameStrata(STRATA[m - 1])
	if not hooked then
		hooked = true
		map:HookScript("OnHide", BackUp)
		frame:HookScript("OnShow", function() if not map:IsShown() then BackUp() end end)
	end
end

local function DetailClick(self)
	local d = self.data
	if not d then return end
	if d.item then
		local _, link = GetItemInfo(d.item)
		if link and HandleModifiedItemClick then HandleModifiedItemClick(link) end
	elseif d.place and d.place.x then
		local pinned, opened = Q.ShowOnMap(d.place)
		if opened then ns.UnderMap() end
		if not pinned then print(PREFIX..L.NO_MAP) elseif not opened then print(PREFIX..L.PINNED) end
	elseif d.kind == "step" then
		open[d.id] = not open[d.id] or nil
		ns.RefreshDetail(true)
	elseif d.kind == "all" then
		for _, i in ipairs(d.chain) do open[i] = not d.allOpen or nil end
		ns.RefreshDetail(true)
	end
end

local function CreateDetailRow(row)
	UI.RowBase(row)
	Header(row)
	row.icon = row:CreateTexture(nil, "OVERLAY")
	row.icon:SetSize(16, 16)
	row.label = UI.Text(row, 11, C.sub)
	row.label:SetPoint("LEFT", 10, 0)
	row.right = UI.Text(row, 11, C.sub, "RIGHT")
	row.right:SetPoint("RIGHT", -6, 0)
	row.text = UI.Text(row, 12, C.text)
	row.OnEnterExtra = DetailTooltip
	row:SetScript("OnClick", DetailClick)
end

local function UpdateDetailRow(row, d)
	local head = d.header and true or false
	SetShown(row.head, head) SetShown(row.headLine, head)
	SetShown(row.text, not head) SetShown(row.label, not head) SetShown(row.right, not head)
	UI.SetSelected(row, d.current == true)
	if head then
		row.head:SetText(d.text)
		row.icon:Hide()
		return
	end
	local text, icon, color, right = d.text, d.icon, d.color or C.text, d.right
	if d.kind == "item" then
		local name, texture, quality, sub = ItemText(d.item)
		text, icon = name or L.LOADING, texture or 134400
		color = quality and { quality.r, quality.g, quality.b } or C.text
		right = sub
	end
	local x = d.x or (TEXT_X + (d.indent or 0))
	row.label:ClearAllPoints()
	row.label:SetPoint("LEFT", 10 + (d.indent or 0), 0)
	row.icon:SetTexture(icon)
	SetShown(row.icon, icon ~= nil)
	if icon and d.kind == "item" then row.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93) else row.icon:SetTexCoord(0, 1, 0, 1) end
	row.icon:ClearAllPoints()
	row.icon:SetPoint("LEFT", x, 0)
	row.label:SetText(d.label or "")
	row.right:SetText(right or "")
	Color(row.right, ((d.place and d.place.x) or d.kind == "all") and C.gold or C.sub)
	row.text:ClearAllPoints()
	row.text:SetPoint("LEFT", x + (icon and 22 or 0), 0)
	row.text:SetPoint("RIGHT", row.right, "LEFT", -6, 0)
	UI.SetFont(row.text, d.size or 12)
	Color(row.text, color)
	row.text:SetText(text)
end

-- 연퀘 단계의 내용은 단계 이름 아래로 들여 쓴다 (indent)
local function AddPlace(out, label, place, indent)
	local text = place.text
	if place.x then text = text..format("  (%.1f, %.1f)", place.x, place.y) end
	out[#out + 1] = { kind = "place", label = label, text = text, place = place, indent = indent, right = place.x and L.MAP or nil }
	if place.item then out[#out + 1] = { kind = "item", item = place.item, indent = indent } end
end

-- 경험치와 돈을 게임 아이콘으로 "[XP] 약 6,600    1[금화] 98[은화]" (아는 것이 없으면 nil)
local XP_ICON = "|TInterface\\Icons\\XP_Icon:14:14:0:0:64:64:6:58:6:58|t "
local COIN = { "%d|TInterface\\MoneyFrame\\UI-GoldIcon:13:13:2:0|t", "%d|TInterface\\MoneyFrame\\UI-SilverIcon:13:13:2:0|t", "%d|TInterface\\MoneyFrame\\UI-CopperIcon:13:13:2:0|t" }
local function Coins(money)
	local t = {}
	for n, v in ipairs({ math.floor(money / 10000), math.floor(money / 100) % 100, money % 100 }) do
		if v > 0 then t[#t + 1] = format(COIN[n], v) end
	end
	return table.concat(t, "  ")
end
local function Number(n)
	local s = tostring(math.floor(n + 0.5))
	return s:len() > 3 and s:sub(1, -4)..","..s:sub(-3) or s
end
local function GainText(xp, exact, money)
	local t = {}
	if not xp then t[1] = L.XP_UNKNOWN elseif xp > 0 then t[1] = XP_ICON..(exact and Number(xp) or format(L.XP_ABOUT, Number(xp))) end
	if money and money > 0 then t[#t + 1] = Coins(money) elseif money and money < 0 then t[#t + 1] = format(L.COST, Coins(-money)) end
	return #t > 0 and table.concat(t, "     ") or nil
end

-- 퀘스트 하나의 시작, 목표, 반납
local function AddQuest(out, id, state, indent, gain)
	local q = ns.Quests[id]
	-- 아이템으로 시작하면 그 아이템을 주는 몬스터(물체) 이름, 그 아래 아이템
	local start = Q.Place(q.b)
	if q.bd then
		local from = Q.Place(q.bd)
		from.item = start.item
		start = from
	end
	AddPlace(out, L.START, start, indent)
	local width = (q3:GetWidth() or 510) - TEXT_X - indent - 30
	local label = L.OBJECTIVE
	for _, o in ipairs(Q.Objectives(id, state)) do
		for _, line in ipairs(Wrap(o.text, width)) do
			out[#out + 1] = { kind = "text", label = label, text = line, indent = indent, color = o.done and COLOR.done or nil }
			label = nil
		end
	end
	for n, t in ipairs(q.t or {}) do AddPlace(out, n == 1 and L.PLACE or nil, Q.Place(t), indent) end
	AddPlace(out, L.TURN_IN, Q.Place(q.e), indent)
	local text = gain and GainText(Q.Gain(id))
	if text then out[#out + 1] = { kind = "text", label = L.GAIN, text = text, indent = indent } end
end

-- 오른쪽 칸에 보일 줄들. opened = 펼친 단계
function ns.BuildDetail(key, id, opened, as)
	local out = {}
	local q, p = ns.Quests[id], Q.Progress(id, as)
	local info = {}
	if q.m and q.m > 0 then info[1] = format(L.MIN_LEVEL, q.m) end
	if q.s > 0 then info[#info + 1] = L.SIDE[q.s] end
	if q.c then info[#info + 1] = Q.ClassNames(Q.As(id, as) or q.c) end
	info = table.concat(info, "  ·  ")
	out[1] = { kind = "title", text = Q.Name(id), size = 15, x = 8, icon = ICON[p.state], color = C.gold, right = Q.Closed(id) and L.CLOSED or L.STATE[p.state] }

	local closed = Q.Closed(id) and { kind = "text", text = L.CLOSED_INFO, x = 10, size = 11, color = C.gold }
	local gap = false
	for _, i in ipairs(p.chain) do gap = gap or ns.Quests[i].gap end
	if p.total > 1 then
		local allOpen = true
		for _, i in ipairs(p.chain) do allOpen = allOpen and opened[i] or false end
		out[2] = { kind = "all", text = info, x = 30, size = 11, color = C.sub, chain = p.chain, allOpen = allOpen,
			right = allOpen and L.CLOSE_ALL or L.OPEN_ALL }
		out[3] = { header = true, text = format(L.CHAIN, p.done, p.total) }
		if closed then out[#out + 1] = closed end
		if gap then out[#out + 1] = { kind = "text", text = L.GAP, x = 10, size = 11, color = C.sub } end
		local function step(i, number, x)
			local s = p.states[i]
			local right = p.open[i] and L.OPEN_NOW or Q.Closed(i) and L.CLOSED or L.STATE[s]
			if i ~= id and #Q.Rewards(key, i) > 0 then right = "|cffffd100"..L.HAS_REWARD.."|r  ·  "..right end
			out[#out + 1] = { kind = "step", id = i, state = s, x = x, icon = ICON[s], color = COLOR[s], right = right,
				text = (opened[i] and L.CLOSE or L.OPEN).." "..number.." "..Q.Name(i), current = i == p.current and p.state ~= "done" }
			if opened[i] then
				AddQuest(out, i, s, x + 12, i ~= id)
				-- 대표 퀘스트의 보상은 맨 아래에 항상 보인다
				for _, item in ipairs(i ~= id and Q.Rewards(key, i) or {}) do
					out[#out + 1] = { kind = "item", item = item, indent = x + 12, label = nil }
				end
			end
		end
		-- 순서가 정해진 단계는 "5.", 함께 할 수 있는 갈래는 들여 써서 "6-A.", 갈래 안에 순서가 있으면 "6-B1."
		local function list(blocks, prefix, x)
			for n, g in ipairs(blocks) do
				local number = (prefix ~= "" and #blocks == 1) and prefix or prefix..n
				if g.branches then
					out[#out + 1] = { kind = "text", text = number..". "..format(L.ANY_ORDER, #g.branches), x = x, size = 11, color = C.gold }
					for b, branch in ipairs(g.branches) do list(branch, number.."-"..string.char(64 + b), x + 16) end
				else
					step(g[1], number..".", x)
				end
			end
		end
		list(Q.Layout(p.chain), "", 10)
	else
		if info ~= "" then out[2] = { kind = "text", text = info, x = 30, size = 11, color = C.sub } end
		if closed then out[#out + 1] = closed end
		if gap then out[#out + 1] = { kind = "text", text = L.GAP, x = 30, size = 11, color = C.sub } end
		AddQuest(out, id, p.states[id], 0)
	end

	-- 던전 퀘스트를 끝낸 뒤 이어지는 퀘스트 (진행 수에는 넣지 않는다)
	local follow = Q.Follow(id, as)
	if #follow > 0 then out[#out + 1] = { header = true, text = L.FOLLOW } end
	for _, i in ipairs(follow) do
		local s = Q.State(i)
		out[#out + 1] = { kind = "step", id = i, state = s, x = 10, icon = ICON[s], color = COLOR[s], right = Q.Closed(i) and L.CLOSED or L.STATE[s],
			text = (opened[i] and L.CLOSE or L.OPEN).." "..Q.Name(i) }
		if opened[i] then AddQuest(out, i, s, 22, true) end
	end

	out[#out + 1] = { header = true, text = L.REWARD }
	local gain = GainText(Q.Gain(id))
	if gain then out[#out + 1] = { kind = "text", text = gain, x = 10 } end
	if p.total > 1 then -- 연퀘를 다 하면 받는 경험치와 돈 (모르는 단계가 있으면 보이지 않는다)
		local xp, exact, money = 0, true, 0
		for _, i in ipairs(p.chain) do
			local a, b, c = Q.Gain(i)
			xp, exact, money = xp and a and xp + a, exact and b, money and c and money + c
		end
		gain = xp and money and GainText(xp, exact, money)
		if gain then out[#out + 1] = { kind = "text", text = format(L.GAIN_ALL, gain), x = 10, size = 11, color = C.sub } end
	end
	local list = Q.Rewards(key, id)
	for _, item in ipairs(list) do out[#out + 1] = { kind = "item", item = item, x = 10 } end
	local later = false
	for _, i in ipairs(follow) do later = later or #Q.Rewards(key, i) > 0 end
	if #list == 0 then out[#out + 1] = { kind = "text", text = not q.r and L.REWARD_UNKNOWN or later and L.REWARD_LATER or L.NO_REWARD, x = 10, color = C.sub } end
	for _, i in ipairs(follow) do
		local items = Q.Rewards(key, i)
		if #items > 0 then out[#out + 1] = { kind = "text", text = format(L.REWARD_OF, Q.Name(i)), x = 10, size = 11, color = C.gold } end
		for _, item in ipairs(items) do out[#out + 1] = { kind = "item", item = item, x = 22 } end
	end
	return out
end

-- ---------------------------------------------------------------------------
-- 고르기, 다시 그리기
-- ---------------------------------------------------------------------------
local function BuildQuestList(key)
	local out, total, done = {}, 0, 0
	local common, class, others = Q.Rows(key, db.allClass)
	local groups = { common, class }
	for _, ids in ipairs(others) do groups[#groups + 1] = ids end
	for n, ids in ipairs(groups) do
		if #ids > 0 then
			local h = { header = true }
			out[#out + 1] = h
			local d = 0
			local count, last = 0, {} -- 미공개 퀘스트는 맨 뒤에 두고 완료 수에 넣지 않는다
			for _, id in ipairs(ids) do
				local p = Q.Progress(id, ids.c)
				local row = { id = id, as = ids.c, name = Q.Name(id), progress = p, closed = Q.Closed(id) or nil }
				if row.closed then last[#last + 1] = row
				else
					out[#out + 1], count = row, count + 1
					if p.state == "done" then d = d + 1 end
				end
			end
			for _, row in ipairs(last) do out[#out + 1] = row end
			if n > 2 then h.text = Q.ClassNames(ids.c) -- 다른 직업: 내 완료 수는 뜻이 없다
			else h.text = (n == 1 and L.QUESTS or L.CLASS_QUESTS).."  |cff888888"..format(L.DONE_COUNT, d, count).."|r" end
			total, done = total + #ids, done + d
		end
	end
	if total == 0 then out[1] = { header = true, text = L.NO_QUESTS } end
	return out
end
ns.BuildQuestList = BuildQuestList

function ns.RefreshDetail(keep)
	if not quest then
		detail:SetData({ { header = true, text = L.SELECT } })
		return
	end
	local now = Q.Progress(quest, questAs).current
	if now ~= current then -- 단계가 넘어갔으면 끝난 단계를 접고 다음 단계를 편다
		if current then open[current] = nil end
		open[now] = true
		current = now
	end
	detail:SetData(ns.BuildDetail(dungeon, quest, open, questAs), keep)
end

local dungeonNames
local function UpdateCrumb()
	if not dungeonNames then
		dungeonNames = {}
		for _, d in ipairs(M.Data:BuildContentList()) do if d.key then dungeonNames[d.key] = d.kr end end
	end
	crumb:SetText((dungeonNames[dungeon] or "")..(quest and ("  |cff888888>|r  "..Q.Name(quest)) or ""))
end

function ns.SelectQuest(id, as)
	quest, questAs = id, as
	-- 처음에는 지금 할 단계만 펼친다 (한 적 없으면 첫 단계, 다 했으면 마지막 = 대표 퀘스트)
	current = id and Q.Progress(id, as).current
	open = current and { [current] = true } or {}
	questList:Refresh()
	ns.RefreshDetail()
	UpdateCrumb()
end

-- 상태가 바뀌었을 때: 고른 것과 스크롤은 그대로
local function Refresh()
	dirty = false
	questList:SetData(BuildQuestList(dungeon), true)
	ns.RefreshDetail(true)
	UpdateCrumb()
end

local shownFor -- 지금 목록이 그려진 던전 (false = 다시 그려야 함)
local function UpdateView()
	if not frame then return end
	local has = M.Data.tab.key == "dungeons" and dungeon ~= nil and ns.Dungeons[dungeon] ~= nil
	local questMode = has and db.mode == "quest" and not M.IsItemSearching()
	SetShown(bossTab, has) SetShown(questTab, has)
	SetShown(frame.c2.title, not has)
	bossTab:SetOn(not questMode) questTab:SetOn(questMode)
	SetShown(frame.c2, not questMode) SetShown(frame.c3, not questMode) SetShown(frame.crumb, not questMode)
	SetShown(q2, questMode) SetShown(q3, questMode) SetShown(crumb, questMode)
	if not questMode then shownFor = nil return end
	if shownFor == dungeon then return end
	shownFor = dungeon
	-- 던전이 바뀌면 첫 퀘스트, 같은 던전으로 돌아왔으면 보던 퀘스트
	local list, first, found = BuildQuestList(dungeon), nil, false
	for _, d in ipairs(list) do
		if d.id then
			first = first or d
			if d.id == quest and d.as == questAs then found = true end
		end
	end
	if not found then quest, questAs = first and first.id, first and first.as end
	questList:SetData(list)
	ns.SelectQuest(quest, questAs)
end

function ns.SetAllClass(on)
	db.allClass = on or nil
	mineButton:SetOn(not on) allButton:SetOn(on)
	shownFor = nil
	UpdateView()
end

function ns.SetMode(mode)
	db.mode = mode
	if mode == "quest" then M.CancelItemSearch() end -- 입력만 하고 아직 찾기 전인 검색도 취소
	if M.ClearRecipePopup then M.ClearRecipePopup() end
	UpdateView()
end

-- ---------------------------------------------------------------------------
-- 창에 붙이기 (Compact 창은 처음 열 때 만들어진다)
-- ---------------------------------------------------------------------------
local function Attach()
	if frame or not _G.MiniAtlasLootCompactFrame then return end
	local f = _G.MiniAtlasLootCompactFrame
	if not (f.c2 and f.c3 and f.crumb and f.c2.title) then return end
	frame = f
	measure = UI.Text(UIParent, 12, C.text)
	measure:Hide()

	local function column(over, rowHeight, create, update)
		local p = UI.Inset(f)
		p:SetAllPoints(over)
		local list = UI.List(p, rowHeight, create, update)
		list:SetPoint("BOTTOMRIGHT", p, "BOTTOMRIGHT", -2, 4)
		return p, list
	end
	q2, questList = column(f.c2, 18, CreateQuestRow, UpdateQuestRow)
	questList:SetPoint("TOPLEFT", q2, "TOPLEFT", 2, -52)
	q3, detail = column(f.c3, ROW_H, CreateDetailRow, UpdateDetailRow)
	detail:SetPoint("TOPLEFT", q3, "TOPLEFT", 2, -6)

	crumb = UI.Text(f, 16, C.text)
	crumb:SetPoint("TOPLEFT", f.crumb, "TOPLEFT")
	crumb:SetPoint("RIGHT", f.itemBox or f, f.itemBox and "LEFT" or "RIGHT", -12, 0)

	-- 가운데 칸 제목 자리의 탭. 두 칸(c2, q2) 어느 쪽이 보여도 위에 있도록 창에 붙인다
	local function tab(text, mode)
		local b = UI.Button(f, 76, 20, text, 12)
		b:SetFrameLevel((f.c2:GetFrameLevel() or 1) + 20)
		b:SetScript("OnClick", function() ns.SetMode(mode) end)
		return b
	end
	bossTab, questTab = tab(L.TAB_BOSS, "boss"), tab(L.TAB_QUEST, "quest")
	bossTab:SetPoint("TOPLEFT", f.c2, "TOPLEFT", 6, -3)
	questTab:SetPoint("LEFT", bossTab, "RIGHT", 4, 0)

	-- 탭 아래: [내 직업] [모든 직업] 중 하나
	local function classButton(text, all)
		local b = UI.Button(q2, 112, 20, text, 11)
		b:SetScript("OnClick", function() ns.SetAllClass(all) end)
		b:SetOn(all == (db.allClass == true))
		return b
	end
	mineButton, allButton = classButton(L.MY_CLASS, false), classButton(L.ALL_CLASS, true)
	mineButton:SetPoint("TOPLEFT", q2, "TOPLEFT", 6, -27)
	allButton:SetPoint("LEFT", mineButton, "RIGHT", 4, 0)

	-- Compact 1.2.12 부터 칸 너비가 바뀐다 (창 크기 · 칸 경계 끌기). 탭과 직업 버튼은 두 개씩 가운데 칸 안에 들게 줄이고,
	-- 퀘스트 내용은 줄바꿈 너비가 달라졌으니 다시 그린다 (OnUpdate 가 0.3초 뒤에 한 번)
	local function fit()
		local w = f.c2:GetWidth()
		if not w or w <= 0 then return end
		local half = math.floor((w - 16) / 2) -- 왼쪽 6 + 사이 4 + 오른쪽 6
		local tw, cw = math.max(36, math.min(76, half)), math.max(36, math.min(112, half))
		bossTab:SetWidth(tw) questTab:SetWidth(tw)
		mineButton:SetWidth(cw) allButton:SetWidth(cw)
	end
	local lastWidth
	function ns.OnColumnsResized()
		fit()
		local w = f.c3:GetWidth() -- q3 는 c3 와 같은 자리
		if w and w > 0 and w ~= lastWidth then
			if lastWidth then dirty = true end
			lastWidth = w
		end
	end
	for _, p in ipairs({ f.c2, f.c3, q2, q3 }) do
		if p.HookScript then p:HookScript("OnSizeChanged", ns.OnColumnsResized) end
	end
	ns.OnColumnsResized()
	function ns.NeedsRefresh() return dirty end

	-- 퀘스트·아이템 정보가 바뀌면 보이는 동안만, 0.3초에 한 번 다시 그린다
	local ev, wait, learn = CreateFrame("Frame", nil, q2), 0, 0
	for _, e in ipairs({ "QUEST_LOG_UPDATE", "QUEST_TURNED_IN", "QUEST_ACCEPTED", "QUEST_REMOVED", "QUEST_DATA_LOAD_RESULT", "GET_ITEM_INFO_RECEIVED" }) do
		pcall(ev.RegisterEvent, ev, e)
	end
	ev:SetScript("OnEvent", function(_, event, id)
		if event ~= "GET_ITEM_INFO_RECEIVED" or askedItems[id] then dirty = true end
	end)
	ev:SetScript("OnUpdate", function(_, elapsed)
		if not shownFor then return end
		learn = learn + (elapsed or 0)
		if learn >= 0.25 and not (InCombatLockdown and InCombatLockdown()) then
			learn = 0
			if Q.Learn() then dirty = true end
		end
		if not dirty then return end
		wait = wait + (elapsed or 0)
		if wait >= 0.3 then wait = 0 Refresh() end
	end)
end

-- ---------------------------------------------------------------------------
-- Compact 의 동작에 맞추기. Compact 는 이 함수들을 항상 ns.이름 으로 부르므로 표의 함수를 감싸면 된다
-- ---------------------------------------------------------------------------
local selectTab = M.SelectTab
function M.SelectTab(...)
	restoring, dungeon = true, nil
	selectTab(...)
	Attach()
	UpdateView()
end
local inDungeon, searchEnded = false, nil
local selectDungeon = M.SelectDungeon
function M.SelectDungeon(key, bossIndex, ...)
	inDungeon = true
	selectDungeon(key, bossIndex, ...)
	inDungeon = false
	Attach()
	dungeon = key
	-- 보스를 콕 집어 열었으면(왼쪽 검색의 보스 줄, 아이템 검색 결과) 보스 탭으로
	if bossIndex and not restoring then db.mode = "boss" end
	restoring = false
	UpdateView()
end
hooksecurefunc(M, "ItemSearch", UpdateView)
hooksecurefunc(M, "EndItemSearch", function()
	searchEnded = GetTime()
	UpdateView()
end)
-- 검색 중에 가운데 칸의 보스를 누르면 (검색을 닫고 같은 순간에 SelectBoss) 그 보스를 보여 준다
hooksecurefunc(M, "SelectBoss", function()
	if inDungeon or restoring or searchEnded ~= GetTime() then return end
	db.mode = "boss"
	UpdateView()
end)

local boot = CreateFrame("Frame")
boot:RegisterEvent("ADDON_LOADED")
boot:SetScript("OnEvent", function(self, _, name)
	if name ~= ADDON then return end
	self:UnregisterEvent("ADDON_LOADED")
	MiniAtlasLootCompactQuestDB = MiniAtlasLootCompactQuestDB or {}
	db = MiniAtlasLootCompactQuestDB
	db.mode = db.mode or "boss"
	-- 게임이 알려 준 이름은 다음에도 쓴다 (언어가 바뀌면 버린다)
	if ns.KO then
		if type(db.names) ~= "table" or db.names.locale ~= "koKR" then db.names = { locale = "koKR", quest = {}, npc = {}, goal = {} } end
		Q.names = db.names
	end
end)
