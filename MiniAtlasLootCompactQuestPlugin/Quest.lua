-- 퀘스트 상태, 이름, 연퀘, 위치, 보상 (화면은 UI.lua)
local _, ns = ...
local Q = {}
ns.Q = Q

local type, pcall, ipairs, tonumber = type, pcall, ipairs, tonumber

-- AreaTable 지역 → 지도(uiMapID). 여기 없는 지역(Forever 신규)은 이름으로 찾는다 (Q.MapOf)
local AREA_MAP = {
	[14] = 1411, [215] = 1412, [17] = 1413, [36] = 1416, [45] = 1417, [3] = 1418, [4] = 1419, [85] = 1420,
	[130] = 1421, [28] = 1422, [139] = 1423, [267] = 1424, [47] = 1425, [1] = 1426, [51] = 1427, [46] = 1428,
	[12] = 1429, [41] = 1430, [10] = 1431, [38] = 1432, [44] = 1433, [33] = 1434, [8] = 1435, [40] = 1436,
	[11] = 1437, [141] = 1438, [148] = 1439, [331] = 1440, [400] = 1441, [406] = 1442, [405] = 1443, [357] = 1444,
	[15] = 1445, [440] = 1446, [16] = 1447, [361] = 1448, [490] = 1449, [493] = 1450, [1377] = 1451, [618] = 1452,
	[1519] = 1453, [1637] = 1454, [1537] = 1455, [1638] = 1456, [1657] = 1457, [1497] = 1458,
}

-- 게임 함수를 부른다. 없거나 오류면 nil
local function try(lib, name, ...)
	local f = lib and lib[name]
	if not f then return nil end
	local ok, a, b, c, d, e, g = pcall(f, ...)
	if ok then return a, b, c, d, e, g end
end
Q.try = try

-- ---------------------------------------------------------------------------
-- 상태: "done" 완료, "ready" 반납 가능, "active" 진행 중, "none" 한 적 없음
-- ---------------------------------------------------------------------------
local function flagged(id)
	local v = try(C_QuestLog, "IsQuestFlaggedCompleted", id)
	if v == nil then v = try(_G, "IsQuestFlaggedCompleted", id) end
	return v == true
end
local function onLog(id)
	local v = try(C_QuestLog, "IsOnQuest", id)
	if v == nil then
		local i = try(_G, "GetQuestLogIndexByID", id)
		v = type(i) == "number" and i > 0
	end
	return v == true
end
function Q.State(id)
	if onLog(id) then
		if try(C_QuestLog, "ReadyForTurnIn", id) == true or try(C_QuestLog, "IsComplete", id) == true then return "ready" end
		return "active"
	end
	return flagged(id) and "done" or "none"
end

local function hasBit(mask, class) return math.floor(mask / 2 ^ (class - 1)) % 2 == 1 end
local function myClass()
	local _, _, class = UnitClass("player")
	return class
end
-- 내 캐릭터가 할 수 있는 퀘스트인가 (진영, 직업)
-- as = 다른 직업 퀘스트를 볼 때 그 직업들의 비트 (Q.As). 진영은 언제나 내 진영
function Q.IsMine(id, as)
	local q = ns.Quests[id]
	if not q then return false end
	local f = UnitFactionGroup and UnitFactionGroup("player")
	if (q.s == 1 and f == "Horde") or (q.s == 2 and f == "Alliance") then return false end
	if q.c then
		if as then
			for class = 1, 11 do if hasBit(q.c, class) and hasBit(as, class) then return true end end
			return false
		end
		local class = myClass()
		if class and not hasBit(q.c, class) then return false end
	end
	return true
end
-- 이 퀘스트를 누구로 볼 것인가: 내가 할 수 있으면 nil, 다른 직업 것이면 그 직업들
function Q.As(id, as)
	if as then return as end
	local c = ns.Quests[id].c
	if c and not Q.IsMine(id) then return c end
end
-- 직업 이름 "마법사, 흑마법사" (게임이 아는 이름)
local CLASS = { "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST", nil, "SHAMAN", "MAGE", "WARLOCK", nil, "DRUID" }
function Q.ClassNames(mask)
	local t = {}
	for class = 1, 11 do
		local token = CLASS[class]
		if token and hasBit(mask, class) then t[#t + 1] = LOCALIZED_CLASS_NAMES_MALE and LOCALIZED_CLASS_NAMES_MALE[token] or token end
	end
	return table.concat(t, ", ")
end

-- 연퀘: 먼저 할 것부터 대표 퀘스트까지 { 번호, ... }
-- 선행 중 하나만 하면 되는 퀘스트(any)는 이미 한 쪽, 없으면 시작 위치를 아는 쪽 하나만 넣는다
local function pickOne(all, as)
	local list = {}
	for _, p in ipairs(all) do if Q.IsMine(p, as) then list[#list + 1] = p end end
	for _, p in ipairs(list) do if Q.State(p) ~= "none" then return { p } end end
	for _, p in ipairs(list) do if ns.Quests[p].b then return { p } end end
	return { list[1] }
end
function Q.Chain(id, as)
	local list, seen = {}, {}
	as = Q.As(id, as)
	local function walk(i)
		if seen[i] then return end
		seen[i] = true
		local q = ns.Quests[i]
		for _, p in ipairs(q.any and pickOne(q.any, as) or {}) do walk(p) end
		for _, p in ipairs(q.p or {}) do
			if Q.IsMine(p, as) then walk(p) end
		end
		list[#list + 1] = i
	end
	walk(id)
	return list
end

-- 연퀘를 순서가 정해진 칸들로 나눈다 → { 칸, ... }. 칸 = { 번호 } 또는 { branches = { 칸들, 칸들, ... } }
-- branches 끼리는 순서 상관없이 함께 할 수 있다. 갈래 하나는 다시 순서가 정해진 칸들이다.
-- 앞뒤가 정해지지 않은 사이끼리 묶은 것이 한 칸, 그 칸에서 앞뒤가 정해진 사이끼리 묶은 것이 한 갈래
function Q.Layout(chain)
	local before = {} -- before[a][b] = b 를 a 보다 먼저 해야 한다
	for _, i in ipairs(chain) do
		before[i] = {}
		for _, k in ipairs({ "p", "any" }) do
			for _, p in ipairs(ns.Quests[i][k] or {}) do
				if before[p] then
					before[i][p] = true
					for b in pairs(before[p]) do before[i][b] = true end
				end
			end
		end
	end
	local function ordered(a, b) return (before[a][b] or before[b][a]) == true end
	-- list 를 ordered(a, b) == want 로 이어진 묶음들로 (순서 유지)
	local function groups(list, want)
		local out, seen = {}, {}
		for _, first in ipairs(list) do
			if not seen[first] then
				seen[first] = true
				local member, todo = { [first] = true }, { first }
				while #todo > 0 do
					local a = table.remove(todo)
					for _, b in ipairs(list) do
						if not seen[b] and ordered(a, b) == want then
							seen[b], member[b] = true, true
							todo[#todo + 1] = b
						end
					end
				end
				local g = {}
				for _, i in ipairs(list) do if member[i] then g[#g + 1] = i end end
				out[#out + 1] = g
			end
		end
		return out
	end
	local function layout(list)
		local out = {}
		for _, g in ipairs(groups(list, false)) do
			if #g == 1 then
				out[#out + 1] = g
			else
				local branches = groups(g, true)
				if #branches == 1 then -- 깔끔히 나뉘지 않으면 (지금 자료에는 없다) 순서대로
					for _, i in ipairs(g) do out[#out + 1] = { i } end
				else
					for n, b in ipairs(branches) do branches[n] = layout(b) end
					out[#out + 1] = { branches = branches }
				end
			end
		end
		return out
	end
	return layout(chain)
end

-- 연퀘 진행: { state =, done = 끝낸 단계 수, total =, current = 지금 할 번호, chain =, states = { [번호] = 상태 },
--   open = { [번호] = true } 앞 단계를 다 끝내서 지금 받을 수 있는 것 (여러 개일 수 있다) }
-- 뒤 단계를 끝냈거나 받았으면 그 앞 단계는 끝낸 것으로 본다
function Q.Progress(id, as)
	local chain = Q.Chain(id, as)
	local r = { states = {}, total = #chain, done = 0, chain = chain }
	local passed = {}
	for n = #chain, 1, -1 do
		local i = chain[n]
		local s = Q.State(i)
		if s == "none" and passed[i] then s = "done" end
		if s ~= "none" then
			for _, k in ipairs({ "p", "any" }) do
				for _, p in ipairs(ns.Quests[i][k] or {}) do passed[p] = true end
			end
		end
		r.states[i] = s
	end
	local started = false
	for _, i in ipairs(chain) do
		local s = r.states[i]
		if s ~= "none" then started = true end
		if s == "done" then r.done = r.done + 1
		-- 받아 둔 퀘스트가 있으면 그것, 아니면 안 한 것 중 첫 단계
		elseif not r.current or (s ~= "none" and r.states[r.current] == "none") then r.current = i end
	end
	r.open = {}
	for _, i in ipairs(chain) do
		local ok = r.states[i] == "none" and r.states[id] ~= "done" and not Q.Closed(i)
		for _, k in ipairs({ "p", "any" }) do
			for _, p in ipairs(ns.Quests[i][k] or {}) do
				if r.states[p] and r.states[p] ~= "done" then ok = false end
			end
		end
		r.open[i] = ok or nil
	end
	local main = r.states[id]
	if main == "done" then r.state, r.done, r.current = "done", r.total, id
	elseif main ~= "none" then r.state = main
	else r.state = started and "active" or "none" end
	return r
end

-- Forever 에 아직 공개되지 않은 것으로 보이는 퀘스트 (화산 심장부와 이어진 것들). 게임이 이 퀘스트를 알거나 내가 했으면 공개된 것
function Q.Closed(id)
	return ns.Quests[id].off ~= nil and Q.State(id) == "none" and try(_G, "HaveQuestData", id) ~= true
end

-- 끝낸 뒤 이어지는 퀘스트 중 (그 직업이) 할 수 있는 것
function Q.Follow(id, as)
	local t = {}
	for _, i in ipairs(ns.Quests[id].f or {}) do if Q.IsMine(i, Q.As(id, as)) then t[#t + 1] = i end end
	return t
end

-- 직업 여러 개가 함께 하는 퀘스트는 중간 단계와 보상이 직업마다 다를 수 있다 (군주 발타라크의 아뮬렛).
-- 내용이 같은 직업끼리 묶는다 → { 직업 비트들, ... }. 내 것과 같으면 뺀다
local function perClass(id)
	local function same(as) return table.concat(Q.Chain(id, as), ",").."|"..table.concat(Q.Follow(id, as), ",") end
	local out, at = {}, {}
	local mine = Q.IsMine(id) and same() or nil
	for class = 1, 11 do
		if CLASS[class] and hasBit(ns.Quests[id].c, class) and not (mine and class == myClass()) then
			local bit = 2 ^ (class - 1)
			local key = same(bit)
			if key ~= mine then
				if at[key] then out[at[key]] = out[at[key]] + bit
				else out[#out + 1] = bit at[key] = #out end
			end
		end
	end
	return out
end

-- 던전의 대표 퀘스트: 모두 하는 것, 내 직업 퀘스트, 다른 직업 퀘스트 { { c = 직업 비트, 번호, ... }, ... } (all 일 때만)
function Q.Rows(key, all)
	local d = ns.Dungeons[key]
	local common, class, others, byClass = {}, {}, {}, {}
	for _, id in ipairs(d and d.rows or {}) do
		if Q.IsMine(id) then
			local t = ns.Quests[id].c and class or common
			t[#t + 1] = id
		end
		if all and ns.Quests[id].c and Q.IsMine(id, ns.Quests[id].c) then
			for _, c in ipairs(perClass(id)) do
				if not byClass[c] then
					byClass[c] = { c = c }
					others[#others + 1] = byClass[c]
				end
				table.insert(byClass[c], id)
			end
		end
	end
	table.sort(others, function(a, b) return a.c < b.c end)
	return common, class, others
end

-- ---------------------------------------------------------------------------
-- 이름, 목표
-- ---------------------------------------------------------------------------
local asked = {}
Q.names = { quest = {}, npc = {}, goal = {} } -- 게임에 물어 받은 이름 (저장됨, UI.lua)

-- 쓸 수 있는 이름인가: 인스턴스 안의 비밀 값(secret), 빈 글, "불러오는 중" 은 아니다
local function plain(t)
	if t == nil or (issecretvalue and issecretvalue(t)) or type(t) ~= "string" or t == "" then return nil end
	if t == UNKNOWNOBJECT or t == UNKNOWN or t == RETRIEVING_DATA or t == RETRIEVING_ITEM_INFO then return nil end
	return t
end
local function tooltipName(link)
	local info = try(C_TooltipInfo, "GetHyperlink", link)
	local line = type(info) == "table" and type(info.lines) == "table" and info.lines[1]
	return plain(type(line) == "table" and line.leftText or nil)
end
-- 퀘스트 툴팁: 제목, 빈 줄, 목표 글. 제목 아래에서 처음 나오는 한국어 문장
local function tooltipGoal(id)
	local info = try(C_TooltipInfo, "GetHyperlink", "quest:"..id)
	local lines = type(info) == "table" and type(info.lines) == "table" and info.lines or {}
	for i = 2, #lines do
		local t = plain(type(lines[i]) == "table" and lines[i].leftText or nil)
		if t and t:find("[\234-\237]") and t:find("[.!?]%s*$") then return t end
	end
end
local function liveTitle(id)
	return plain(try(C_QuestLog, "GetTitleForQuestID", id)) or plain(try(C_QuestLog, "GetQuestInfo", id))
end

-- 한국어 이름이 자료에 없는 퀘스트와 NPC 를 게임에 물어본다. 처음 물으면 게임이 서버에서 받아 오므로 조금 뒤 다시 묻는다.
-- 부를 때마다 몇 개씩. 반환: 새 이름을 얻었나
local queue, pos
local function ask(e) -- 반환: 새로 얻었나, 다 얻었나
	if e.npc then
		local t = tooltipName("unit:Creature-0-0-0-0-"..e.npc.."-0000000000")
		if t and t:find("[\234-\237]") then Q.names.npc[e.npc] = t return true, true end
	else
		local q, id = ns.Quests[e.quest], e.quest
		local got = false
		if not q.k and not Q.names.quest[id] then
			local t = liveTitle(id) or tooltipName("quest:"..id)
			if t and t:find("[\234-\237]") then Q.names.quest[id] = t got = true end
		end
		if not q.ko and not Q.names.goal[id] then
			local t = tooltipGoal(id)
			if t then Q.names.goal[id] = t got = true end
		end
		try(C_QuestLog, "RequestLoadQuestByID", id) -- 보상을 모르는 퀘스트도 불러온다 (Q.Rewards 가 게임에 묻고, 게임을 끄면 캐시에 남는다)
		if HaveQuestData and try(_G, "HaveQuestData", id) ~= true then return got end
		if (q.k or Q.names.quest[id]) and (q.ko or Q.names.goal[id]) then return got, true end
		return got
	end
end
function Q.Learn()
	if not ns.KO then return false end
	if not queue then
		queue, pos = {}, 1
		for id, q in pairs(ns.Quests) do if not q.r or not (q.k or Q.names.quest[id]) or not (q.ko or Q.names.goal[id]) then queue[#queue + 1] = { quest = id, tries = 0 } end end
		for key, p in pairs(ns.Places) do
			local npc = not p.k and tonumber(key:match("^U(%d+)"))
			if npc and not Q.names.npc[npc] then queue[#queue + 1] = { npc = npc, tries = 0 } end
		end
	end
	local got, now = false, GetTime()
	for _ = 1, 4 do
		local e = queue[pos]
		if not e or (e.at and e.at > now) then break end
		pos = pos + 1
		local new, done = ask(e)
		got = got or new or false
		if not done then
			e.tries, e.at = e.tries + 1, now + 2
			if e.tries < 5 then queue[#queue + 1] = e end
		end
	end
	return got
end

function Q.Name(id)
	local t = liveTitle(id) or Q.names.quest[id]
	if t then return t end
	if not asked[id] then -- 서버에 한 번 물어본다 (오면 QUEST_DATA_LOAD_RESULT)
		asked[id] = true
		try(C_QuestLog, "RequestLoadQuestByID", id)
	end
	local q = ns.Quests[id]
	return q and (ns.KO and q.k or q.n) or ("#"..id)
end

-- 목표 줄들: 받은 퀘스트면 게임의 진행 수, 아니면 저장된 글 (한국어 글이 없으면 게임이 아는 목표 이름, 그것도 없으면 영어)
function Q.Objectives(id, state)
	local q = ns.Quests[id]
	if state == "active" or state == "ready" or (ns.KO and not q.ko and not Q.names.goal[id]) then
		local out = {}
		local t = try(C_QuestLog, "GetQuestObjectives", id)
		for _, o in ipairs(type(t) == "table" and t or {}) do
			-- 게임이 이름을 아직 모르면 "0/7" 이나 ": 0/7" 만 온다
			if type(o.text) == "string" and o.text:gsub("%d+/%d+", ""):find("[^%s:]") then out[#out + 1] = { text = o.text, done = o.finished } end
		end
		if #out > 0 then return out end
	end
	local text = ns.KO and (q.ko or Q.names.goal[id]) or q.o
	return text and { { text = text } } or {}
end

-- ---------------------------------------------------------------------------
-- 위치: { text =, x =, y =, area = } (x 가 있을 때만 지도에 찍을 수 있다), item = 아이템으로 시작
-- ---------------------------------------------------------------------------
local function placeName(key, p)
	if not ns.KO then return p.n end
	local npc = not p.k and tonumber(key:match("^U(%d+)"))
	return p.k or (npc and Q.names.npc[npc]) or p.n
end

function Q.Place(key)
	local L = ns.L
	if not key then return { text = L.UNKNOWN } end
	if key == "D" then return { text = L.IN_DUNGEON } end
	local item = key:match("^I(%d+)")
	if item then return { text = L.ITEM_START, item = tonumber(item) } end
	local p = ns.Places[key]
	if not p then return { text = L.UNKNOWN } end
	local text = placeName(key, p) or L.OBJECT
	if p.d then return { text = text } end -- 던전 안: 이름만
	local info = p.m and try(C_Map, "GetMapInfo", p.m)
	local zone = type(info) == "table" and info.name or (p.a and try(C_Map, "GetAreaInfo", p.a))
	if zone then text = text.."  ·  "..zone end
	if p.sub then text = text.."  ·  "..p.sub end
	if not p.x then return { text = text.."  ·  "..L.NO_COORDS } end
	return { text = text, map = p.m, area = p.a, x = p.x, y = p.y }
end

local mapByArea = {}
function Q.MapOf(area)
	if AREA_MAP[area] then return AREA_MAP[area] end
	if mapByArea[area] == nil then
		mapByArea[area] = false
		local want = try(C_Map, "GetAreaInfo", area)
		for id = 1400, want and 3200 or 0 do
			local info = try(C_Map, "GetMapInfo", id)
			if type(info) == "table" and info.name == want and info.mapType == 3 then mapByArea[area] = id break end
		end
	end
	return mapByArea[area] or nil
end

-- 게임 지도에 핀을 찍고 그 지도를 연다 (전투 중에는 핀만). 반환: 핀을 찍었나, 지도를 열었나
-- 지도는 C_Map.OpenWorldMap 으로 연다: 게임 UI 의 Lua 함수 OpenWorldMap 을 애드온이 부르면 전투 중 지도 조작이 막힌다 (taint)
function Q.ShowOnMap(place)
	local map = place.x and (place.map or Q.MapOf(place.area))
	if not map then return false, false end
	local pinned, opened = false, false
	if try(C_Map, "CanSetUserWaypointOnMap", map) ~= false then
		local point = try(UiMapPoint, "CreateFromCoordinates", map, place.x / 100, place.y / 100)
		if point and C_Map.SetUserWaypoint then pinned = pcall(C_Map.SetUserWaypoint, point) end
	end
	if not (InCombatLockdown and InCombatLockdown()) and C_Map.OpenWorldMap then
		opened = pcall(C_Map.OpenWorldMap, map)
	end
	return pinned, opened
end

-- ---------------------------------------------------------------------------
-- 보상 아이템: 자료(r)에 있으면 그것. 모르는 퀘스트만 AtlasLoot 의 던전 "Quest Rewards" 줄에서 (글자 줄 = 영어 퀘스트 이름, 그 아래가 아이템). 없으면 게임 API
-- ---------------------------------------------------------------------------
local QUEST_ICON = "INV_Misc_Note_01" -- AtlasLoot QuestRewards.lua 의 글자 줄 아이콘
local rewardCache = {}
local function atlasRewards(key)
	if rewardCache[key] then return rewardCache[key] end
	local content = ns.Compact.Data:GetContent(key)
	local found = {}
	for _, entry in ipairs(type(content) == "table" and type(content.items) == "table" and content.items or {}) do
		for diff, rows in pairs(type(entry) == "table" and entry.ExtraList and entry or {}) do
			if type(diff) == "number" and type(rows) == "table" then
				local list
				for _, e in ipairs(rows) do
					if type(e) == "table" and e[2] == QUEST_ICON and type(e[4]) == "string" then
						list = {}
						found[e[4]] = list
					elseif list and type(e) == "table" and type(e[2]) == "number" then
						list[#list + 1] = e[2]
					else
						list = nil
					end
				end
			end
		end
	end
	if next(found) then rewardCache[key] = found end
	return found
end

local REWARD_API = {
	{ "GetNumQuestLogChoices", "GetQuestLogChoiceInfo" },
	{ "GetNumQuestLogRewards", "GetQuestLogRewardInfo" },
}
-- AtlasLoot 줄은 이름으로만 찾을 수 있어서, 이름이 같은 앞 단계에는 붙이지 않는다 (이 던전 목록의 퀘스트만)
local function inDungeon(key, id)
	local d = ns.Dungeons[key]
	for _, i in ipairs(d.rows) do if i == id then return true end end
	for _, i in ipairs(d.steps) do
		if i == id then
			for _, r in ipairs(d.rows) do if ns.Quests[r].n == ns.Quests[id].n and Q.IsMine(r, Q.As(id)) then return false end end
			return true
		end
	end
	return false
end
-- 경험치와 돈 → 경험치, 정확한가, 돈(코퍼). 모르면 nil
-- 게임이 알려 주면 그 값(내 레벨에 맞춘 것), 아니면 자료의 값을 내 레벨에 맞춘 대략의 값. 최고 레벨이면 경험치는 0
local function live(fn, id)
	local v = try(_G, fn, id)
	if v == nil or (issecretvalue and issecretvalue(v)) or type(v) ~= "number" or v <= 0 then return nil end
	return v
end
function Q.Gain(id)
	local q = ns.Quests[id]
	local money = live("GetQuestLogRewardMoney", id) or q.g
	local xp = live("GetQuestLogRewardXP", id)
	if xp then return xp, true, money end
	local level = UnitLevel and UnitLevel("player") or 1
	if level >= ((GetMaxPlayerLevel and GetMaxPlayerLevel()) or 60) then return 0, true, money end
	if not q.x then return nil, false, money end
	-- 퀘스트보다 6레벨 이상 높으면 80%, 60%, 50% 로 준다
	xp = q.x * math.max(5, math.min(10, 2 * (q.l - level) + 20)) / 10
	return xp > 1000 and math.floor((xp + 25) / 50) * 50 or math.floor(xp + 0.5), xp == 0, money
end

function Q.Rewards(key, id)
	if ns.Quests[id].r then return ns.Quests[id].r end
	local list = inDungeon(key, id) and atlasRewards(key)[ns.Quests[id].n]
	if list and #list > 0 then return list end
	list = {}
	for _, fn in ipairs(REWARD_API) do
		local n = try(_G, fn[1], id)
		for i = 1, type(n) == "number" and n or 0 do
			local _, _, _, _, _, itemID = try(_G, fn[2], i, id)
			if type(itemID) == "number" and itemID > 0 then list[#list + 1] = itemID end
		end
	end
	return list
end
