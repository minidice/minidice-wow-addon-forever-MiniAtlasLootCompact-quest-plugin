# 게임 없이 시험: 실제 Compact 와 AtlasLoot 파일에 플러그인을 얹어 본다.  python tests/test.py
#   COMPACT_DIR = MiniAtlasLootCompact-Forever 폴더, ADDONS_DIR = 게임 AddOns 폴더
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
COMPACT = os.environ.get('COMPACT_DIR', os.path.join(ROOT, '..', 'MiniAtlasLootCompact-Forever'))
PLUGIN = os.path.join(ROOT, 'MiniAtlasLootCompactQuestPlugin')

# Compact 의 시험 준비 코드(원본 파일 불러오기)를 그대로 쓴다. 던전 모듈에 퀘스트 보상 파일만 더한다
__file__ = os.path.join(COMPACT, 'tests', 'test.py')
setup = open(__file__, encoding='utf-8').read().split("dump=")[0]
setup = setup.replace("'AtlasLootContinued_DungeonsAndRaids':['data-forever.lua']",
                      "'AtlasLootContinued_DungeonsAndRaids':['data-forever.lua','data-forever-quests.lua','QuestRewards.lua']")
# 플러그인은 Compact 파일 다음, 창을 처음 열기 전에 불러온다
exec(setup.split("out=lua.eval('''function(ns)")[0])
lua.eval('function() local b = __frames[#__frames] b.__scripts.OnEvent(b, "ADDON_LOADED", "MiniAtlasLootCompact") end')()

fails = []
def check(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond: fails.append(msg)

lua.execute('''
  hooksecurefunc = function(t, k, f) local o = t[k] t[k] = function(...) o(...) f(...) end end
  __DONE, __LOG, __READY, __MAP, __PRINT = {}, {}, {}, nil, {}
  C_QuestLog = {
    IsQuestFlaggedCompleted = function(i) return __DONE[i] or false end,
    IsOnQuest = function(i) return __LOG[i] or false end,
    ReadyForTurnIn = function(i) return __READY[i] or false end,
    GetQuestObjectives = function(i) return { { text = "0/1 live "..i, finished = false } } end,
  }
  UnitClass = function() return "Warrior", "WARRIOR", 1 end
  C_Map.GetMapInfo = function(i) return { name = "Map"..i, mapType = 3 } end
  C_Map.CanSetUserWaypointOnMap = function() return true end
  C_Map.SetUserWaypoint = function(p) __MAP = p end
  UiMapPoint = { CreateFromCoordinates = function(m, x, y) return { m, x, y } end }
  __NOW = 1 GetTime = function() return __NOW end
  C_Map.OpenWorldMap = function(m) __OPEN = m end
  print = function(s) __PRINT[#__PRINT + 1] = s end
''')
check(lua.eval('MiniAtlasLootCompact ~= nil'), 'Compact exposes its table')
pl = lua.table()
def load_plugin(t):
    for line in open(os.path.join(PLUGIN, 'MiniAtlasLootCompactQuestPlugin.toc'), encoding='utf-8'):
        line = line.strip()
        if line and not line.startswith('#'): run(os.path.join(PLUGIN, *line.split('\\')), 'MiniAtlasLootCompactQuestPlugin', t)
before = lua.eval('#__frames')
load_plugin(pl)
lua.eval('function(p) p.Quests[95042].k, p.Quests[95042].ko = nil, nil end')(pl) # 3-3 시험용: 한국어가 빠진 퀘스트
lua.eval('function(n) for i = n + 1, #__frames do local e = __frames[i].__scripts.OnEvent if e then e(__frames[i], "ADDON_LOADED", "MiniAtlasLootCompactQuestPlugin") end end end')(before)
lua.eval('SlashCmdList.MINIATLASLOOTCOMPACT("")')

# 화면에 보이는 줄 읽기
lua.execute('''
  function __visible(f) while f do if rawget(f, "__hidden") then return false end f = rawget(f, "__parent") end return true end
  function __find(text) -- 글자가 text 인 보이는 버튼
    for _, f in ipairs(__frames) do if f.text and f.text.__text == text and __visible(f) then return f end end
  end
  function __rows(kind) -- 보이는 목록 행
    local out = {}
    for _, f in ipairs(__frames) do
      if f.data and __visible(f) and ((kind == "quest" and (f.data.progress or (f.data.header and f.right and not f.label))) or (kind == "detail" and f.label and f.right)) then out[#out + 1] = f end
    end
    return out
  end
''')
go = lua.eval('function(ns, key, boss) ns.SelectDungeon(key, boss) end')
def qrows():
    r = lua.eval('''function() local o = {} for _, f in ipairs(__rows("quest")) do if f.data.id then
      o[#o + 1] = f.data.id.."|"..f.name.__text.."|"..f.data.progress.state.."|"..f.right.__text.."|"..tostring(f.icon.__tex) end end return table.concat(o, "\\n") end''')()
    return [x.split('|') for x in r.split('\n')] if r else []
def drows(key, quest, step=None):
    r = lua.eval('''function(p, key, id, step) local o = {} for _, d in ipairs(p.BuildDetail(key, id, { [step or id] = true })) do
      o[#o + 1] = (d.header and "#" or (d.kind..":"..(d.label or "")..":"))..(d.text or tostring(d.item)) end return table.concat(o, "\\n") end''')(pl, key, quest, step)
    return r.split('\n')

vis = lambda p: lua.eval('function() return %s and __visible(%s) or false end' % (p, p))()
F = 'MiniAtlasLootCompactFrame'

# 1. 탭
go(ns, 'TheDeadminesForever')
check(lua.eval('__find("보스") ~= nil and __find("퀘스트") ~= nil'), 'boss/quest tabs on a dungeon')
check(vis(F + '.c2') and vis(F + '.c3') and not qrows(), 'boss view first')
lua.eval('__find("퀘스트").__scripts.OnClick(__find("퀘스트"))')
check(not vis(F + '.c2') and not vis(F + '.c3'), 'quest tab hides the boss and loot columns')
rows = qrows()
for r in rows: print('   ', r[:4])
names = [r[1] for r in rows]
check('데피아즈단' in names and all(r[2] == 'none' for r in rows), 'Deadmines: Alliance quests in Korean, all not started')
check(lua.eval('MiniAtlasLootCompactQuestDB.mode') == 'quest', 'tab is saved')

# 2. 상태
DEF = 166
chain = list(lua.eval('function(p, i) return p.Q.Chain(i) end')(pl, DEF).values())
print('    chain', chain)
check(chain[-1] == DEF and 155 in chain and len(chain) > 3, 'chain ends at the dungeon quest')
def state(done=(), log=(), ready=()):
    lua.eval('function(d, l, r) __DONE, __LOG, __READY = {}, {}, {} for _, i in ipairs(d) do __DONE[i] = true end for _, i in ipairs(l) do __LOG[i] = true end for _, i in ipairs(r) do __READY[i] = true end end')(lua.table(*done), lua.table(*log), lua.table(*ready))
def prog(i):
    p = lua.eval('function(p, i) return p.Q.Progress(i) end')(pl, i)
    return p['state'], p['done'], p['total'], p['current']
n = len(chain)
check(prog(DEF) == ('none', 0, n, chain[0]), 'never done')
state(done=chain[:2]); check(prog(DEF) == ('active', 2, n, chain[2]), 'two steps done = in progress 2/%d' % n)
state(done=[155]); check(prog(DEF) == ('active', n - 1, n, DEF), 'a later step done counts the earlier ones')
state(log=[DEF]); check(prog(DEF) == ('active', n - 1, n, DEF), 'on the dungeon quest')
state(log=[DEF], ready=[DEF]); check(prog(DEF)[0] == 'ready', 'ready to turn in')
state(done=[DEF]); check(prog(DEF) == ('done', n, n, DEF), 'completed')
# 이벤트로 목록이 바뀐다
lua.eval('''function() for _, f in ipairs(__frames) do if f.__scripts.OnEvent and f.__scripts.OnUpdate and rawget(f, "__parent") and rawget(f, "__parent") ~= MiniAtlasLootCompactFrame then
  f.__scripts.OnEvent(f, "QUEST_TURNED_IN", 166) f.__scripts.OnUpdate(f, 1) end end end''')()
r = [x for x in qrows() if x[0] == str(DEF)][0]
check(r[2] == 'done' and r[3] == '%d/%d' % (n, n) and 'Ready' in r[4], 'row refreshes on the quest event (%s)' % r)
state()

# 3. 내용
d = drows('TheDeadminesForever', DEF)
for x in d: print('    ', x)
check(sum(x.startswith('item') for x in d) == 3, 'rewards from AtlasLoot, once')
check(any(x.startswith('place:시작:그라이언') and '(56.3, 47.5)' in x for x in d), 'start NPC with zone and coordinates')
check('place:위치:에드윈 밴클리프' in d, 'inside the dungeon: name only')
check(sum(x.startswith('step') for x in d) == n and sum(x.startswith('place:시작') for x in d) == 1, 'whole chain listed, one step expanded')
lua.eval('function(p) p.Q.ShowOnMap(p.Q.Place("U234")) end')(pl)
check(lua.eval('__MAP[1] == 1436 and math.abs(__MAP[2] - 0.563) < 1e-6 and __OPEN == 1436'), 'map pin in Westfall')
lua.eval('function(p) p.Q.ShowOnMap(p.Q.Place("U258023")) end')(pl)
check(lua.eval('__MAP[1] >= 2000'), 'new zone has its own map')

state(done=[5382, 5515])
check(prog(5384)[3] == 5384, 'one of two alternative steps is enough')
state()
rw = lua.eval('function(p, k, i) return #p.Q.Rewards(k, i) end')
lua.execute('UnitClass = function() return "", "", 2 end') # 성기사 퀘스트
check(rw(pl, 'BlackfathomDeepsForever', 1654) == 0 and rw(pl, 'BlackfathomDeepsForever', 1806) > 0, 'same-named earlier step gets no reward')
lua.execute('UnitClass = function() return "", "", 1 end')
lua.execute('''
  local function strata(f, s) f.__s = s f.GetFrameStrata = function(self) return self.__s end f.SetFrameStrata = function(self, v) self.__s = v end
    f.__hook = {} f.HookScript = function(self, k, fn) self.__hook[k] = fn end end
  WorldMapFrame = { IsShown = function() return true end }
  strata(WorldMapFrame, "HIGH") strata(MiniAtlasLootCompactFrame, "HIGH")
''')
layer = lambda: lua.eval('MiniAtlasLootCompactFrame.__s')
place = lua.eval('function() for _, f in ipairs(__rows("detail")) do if f.data.place and f.data.place.x then f.__scripts.OnClick(f) return end end end')
place(); place()
check(vis(F) and layer() == 'MEDIUM', 'window stays open, just under the map')
lua.execute('WorldMapFrame.__hook.OnHide()')
check(layer() == 'HIGH', 'window comes back up when the map closes')
place(); check(layer() == 'MEDIUM', 'and again'); lua.execute('WorldMapFrame.__hook.OnHide()')
lua.execute('MiniAtlasLootCompactFrame:Hide()')
lua.eval('SlashCmdList.MINIATLASLOOTCOMPACT("")')
check(bool(qrows()), 'reopened window keeps the quest view')

d = drows('TheDeadminesForever', 373)
print('    ', d)
check('place:시작:에드윈 밴클리프' in d and 'item::2874' in d, 'item start: who drops it, and the item')
d = drows('TheDeadminesForever', 92753)
for x in d: print('    ', x)
check(sum(x.startswith('step') for x in d) == 11 and any('알바' in x or 'Alba Fairmoon' in x for x in d) and not any('미확인' in x for x in d), 'Destruction in Deadmines: whole chain, follow-up, no unknown')
heads = [x for x in d if '갈래는 순서 상관없이' in x]
check(len(heads) == 2 and any('1-A. 우물 검사' in x for x in d) and any('1-B. 멀록 아가미' in x for x in d)
      and any('5-B2. 폭파는 멀찍이서' in x for x in d) and any('7. 죽음의 폐광' in x for x in d), 'steps in any order are shown as branches')
opens = lambda i: sorted(lua.eval('function(p, i) local t = {} for k in pairs(p.Q.Progress(i).open) do t[#t + 1] = k end return t end')(pl, i).values())
check(opens(92753) == [92742, 92744], 'both first steps can be taken')
state(done=[92748]); check(opens(92753) == [92749, 92750], 'both branches can be taken')
state(done=[92749]); check(opens(92753) == [92750], 'the other branch is still open')
state()
def flat(blocks): return [list(flat(b) for b in g['branches'].values()) if g['branches'] else g[1] for g in blocks.values()]
lay = lambda i: flat(pl['Q']['Layout'](pl['Q']['Chain'](i)))
check(lay(7631)[-2:] == [[[7623, 7624, 7625, 7629], [[[7626], [7627], [7628]], 7630]], 7631], 'branches inside a branch')
lua.execute('UnitFactionGroup = function() return "Horde" end')
check(lay(6163) == [[[6022], [6042], [6133]], [[6135], [6136]], 6163], 'two groups in a row')
lua.execute('UnitFactionGroup = function() return "Alliance" end')
# 접기, 펼치기 (화면)
def steps(): # 펼친 단계 번호
    r = lua.eval('''function() local o = {} for _, f in ipairs(__rows("detail")) do if f.data.kind == "step" and f.text.__text:find("[-]", 1, true) then o[#o + 1] = f.data.id end end return table.concat(o, ",") end''')()
    return [int(x) for x in r.split(',')] if r else []
click = lua.eval('function(id) for _, f in ipairs(__rows("detail")) do if f.data.id == id or f.data.kind == id then f.__scripts.OnClick(f) return end end end')
pick = lua.eval('function(p, id) p.SelectQuest(id) end')
lua.eval('function() for _, f in ipairs(__frames) do rawset(f, "__h", 2000) end end')()
pick(pl, DEF); check(steps() == chain[:1], 'never done: first step open')
click(chain[2]); check(steps() == [chain[0], chain[2]], 'a click opens another step')
click(chain[0]); check(steps() == [chain[2]], 'a click closes a step')
click('all'); check(steps() == chain, 'expand all')
click('all'); check(steps() == [], 'collapse all')
state(done=chain[:3]); pick(pl, DEF); check(steps() == [chain[3]], 'in progress: current step open')
state(done=chain[:4]); lua.eval('function(p) p.RefreshDetail(true) end')(pl); check(steps() == [chain[4]], 'open step moves on with the chain')
state(done=chain); pick(pl, DEF); check(steps() == [DEF], 'all done: last step open')
state(); pick(pl, DEF)

# 목록 줄의 도움말: 지금 할 수 있는 단계가 모두 나온다
lua.execute('__TT = {} local add = GameTooltip.AddLine GameTooltip.AddLine = function(self, t) __TT[#__TT + 1] = t end')
lua.eval('function(id) for _, f in ipairs(__rows("quest")) do if f.data.id == id then f:OnEnterExtra() end end end')(92753)
check(sum('지금 할 단계' in x for x in lua.eval('__TT').values()) == 2, 'row tooltip lists both first steps')

# 보상: 대표 퀘스트에 없으면 이어지는 퀘스트의 것까지
d = drows('StratholmeLivingForever', 5848)
at = d.index('#보상')
check('XP_Icon' in d[at + 1] and '약 13,850' in d[at + 1] and '1|TInterface\\MoneyFrame\\UI-GoldIcon' in d[at + 1] and '98|TInterface\\MoneyFrame\\UI-SilverIcon' in d[at + 1] and '이어지는 퀘스트에서 줍니다' in ' '.join(d[at:]) and any('탤런의 꿈' in x for x in d[at:]) and sum(x.startswith('item') for x in d[at:]) == 5, 'Of Love and Family: rewards of its last follow-up')
check(any('탤런의 꿈' in x for x in d[:at]), 'follow-ups are followed to the end')

# 아직 공개되지 않은 퀘스트
d = drows('UpperBlackrockSpireForever', 6821)
check(any('아직 공개되지 않은' in x for x in d) and opens(6821) == [], 'Molten Core chain: not released')
last = [r for r in lua.eval('function(p) return p.BuildQuestList("BlackrockDepthsForever") end')(pl).values() if r['id'] and not r['as']]
check([r['id'] for r in last if r['closed']] == [7848], 'listed, marked')
lua.execute('HaveQuestData = function() return true end'); check(not pl['Q']['Closed'](6821), 'opens by itself when the game knows it'); lua.execute('HaveQuestData = nil')

# 3-2. 직업 보기
idsOf = lambda: [int(r[0]) for r in qrows()]
press = lambda t: lua.eval('function(t) local b = __find(t) b.__scripts.OnClick(b) end')(t)
go(ns, 'BlackfathomDeepsForever')
mine = idsOf(); press('모든 직업'); every = idsOf()
check(1806 not in mine and 1806 in every and set(mine) < set(every), 'all classes: %d -> %d quests' % (len(mine), len(every)))
check(len(lua.eval('function(p) return p.Q.Chain(1806) end')(pl)) > 3, "another class's chain is whole")
check(lua.eval('MiniAtlasLootCompactQuestDB.allClass') is True, 'class choice is saved')
pick(pl, 1806)
press('내 직업'); check(idsOf() == mine, 'my class only again')
# 여러 직업이 함께 하는 퀘스트: 중간 단계와 보상이 직업마다 다르면 직업마다 한 줄
groups = lambda k: {int(g['c']): [x for n, x in g.items() if n != 'c'] for g in lua.eval('function(p, k) local _, _, o = p.Q.Rows(k, true) return o end')(pl, k).values()}
g = groups('ScholomanceForever')
check(8992 in g.get(4, []) and 8992 in g.get(256, []) and 260 not in g, "Valthalak's amulet: hunter and warlock apart")
chain = lambda i, c: list(lua.eval('function(p, i, c) return p.Q.Chain(i, c) end')(pl, i, c).values())
cls = lambda i, c: all(pl['Quests'][x]['c'] is None or int(pl['Quests'][x]['c']) & c for x in chain(i, c))
check(cls(8992, 4) and cls(8992, 256) and chain(8992, 4) != chain(8992, 256), 'each class sees its own steps')
det = lua.eval('function(p, c) local t = {} for _, r in ipairs(p.BuildDetail("ScholomanceForever", 8992, {}, c)) do t[#t + 1] = (r.text or "") end return table.concat(t, "\\n") end')
check(det(pl, 256) != '' and '사냥꾼' not in det(pl, 256), 'the detail names one class')
# 경험치: 내 레벨에 따라 줄고, 최고 레벨은 없음, 게임이 알려 주면 그 값
gain = lambda i: tuple(lua.eval('function(p, i) local a, b, c = p.Q.Gain(i) return a, b, c end')(pl, i))
lv = lambda n: lua.execute('UnitLevel = function() return %d end' % n)
was = lua.eval('UnitLevel')
lv(18); a = gain(92753); lv(24); b = gain(92753); lv(40); c = gain(92753); lv(60); e = gain(92753)
check(a == (2700, False, 1000) and b[0] == 2150 and c[0] == 1350 and e[0] == 0, 'XP by level %s %s %s' % (a, b, c))
lv(18); lua.execute('GetQuestLogRewardXP = function() return 2777 end'); check(gain(92753)[:2] == (2777, True), 'XP from the game first')
lua.execute('GetQuestLogRewardXP = nil'); lua.globals().UnitLevel = was
check(set(pl['Quests'][1958]['r'].values()) == {9517, 7515}, 'Uldaman mage: staff and orb')

# Forever: 얼라이언스 주술사, 호드 성기사
q_chain = lua.eval('function(p, i) return p.Q.Chain(i) end')
check(list(q_chain(pl, 8413).values()) == [8411, 8412, 8413], 'Alliance shaman: Sunken Temple chain')
st = lua.eval('function(p, k) local t = {} local _, _, o = p.Q.Rows(k, true) for _, g in ipairs(o) do for _, i in ipairs(g) do t[#t + 1] = i end end return t end')
check({8413, 8418} <= set(st(pl, "TheTempleOfAtal'HakkarForever").values()), 'Alliance: shaman and paladin quests in the Sunken Temple')
check(96264 in st(pl, 'RazorfenKraulForever').values() and 97169 in st(pl, 'ScholomanceForever').values(), 'Alliance shaman: Razorfen Kraul, Scholomance')
lua.execute('UnitFactionGroup = function() return "Horde" end')
check(list(q_chain(pl, 8413).values())[-1] == 8413 and 8413 in st(pl, "TheTempleOfAtal'HakkarForever").values(), 'Horde shaman too')
check({95042, 95140} <= set(st(pl, 'BlackfathomDeepsForever').values()) and 97179 in st(pl, 'StratholmeLivingForever').values(), 'Horde paladin: Blackfathom, Stratholme')
lua.execute('UnitFactionGroup = function() return "Alliance" end')
go(ns, 'TheDeadminesForever')

# 3-3. 자료에 없는 한국어 이름은 게임에 물어본다 (두 번째에 대답)
lua.execute('__ASK = {} C_TooltipInfo = { GetHyperlink = function(l) __ASK[l] = (__ASK[l] or 0) + 1 if __ASK[l] > 1 then return { lines = { { leftText = "한글이름" }, { leftText = " " }, { leftText = "한글 목표입니다." } } } end end }')
lua.eval('function(p) for i = 1, 400 do __NOW = __NOW + 0.25 p.Q.Learn() end end')(pl)
check(lua.eval('function(p) return p.Q.Name(95042) end')(pl) == '한글이름' and lua.eval('MiniAtlasLootCompactQuestDB.names.quest[95042]') == '한글이름', 'a missing Korean name is asked of the game and kept')
check(lua.eval('function(p) return p.Q.Objectives(95042, "none")[1].text end')(pl) == '한글 목표입니다.', 'a missing Korean goal is asked too')
left = lua.eval('function(p) local n = 0 for k, v in pairs(p.Places) do if k:find("^U") and not v.k and not p.Q.names.npc[tonumber(k:sub(2))] then n = n + 1 end end return n end')(pl)
check(left == 0, 'every NPC name asked')
lua.execute('__NOW = 1 C_TooltipInfo = nil')

# 4. 탭을 오가기
lua.eval('__find("보스").__scripts.OnClick(__find("보스"))')
check(vis(F + '.c2') and vis(F + '.c3') and vis(F + '.crumb') and not qrows(), 'back to bosses')
lua.eval('__find("퀘스트").__scripts.OnClick(__find("퀘스트"))')
lua.eval('function(ns) ns.ItemSearch("item") end')(ns)
check(vis(F + '.c3') and not qrows(), 'item search shows the loot column')
lua.eval('function(ns) ns.EndItemSearch() end')(ns)
check(not vis(F + '.c3') and qrows(), 'quests again after the search')
lua.eval('function(ns) ns.ItemSearch("item") ns.CancelItemSearch() ns.SelectBoss(2) end')(ns)
check(vis(F + '.c3') and not qrows(), 'boss clicked during a search is shown')
lua.eval('__find("퀘스트").__scripts.OnClick(__find("퀘스트"))')
lua.execute('__NOW = 2')
lua.eval('function(ns) ns.SelectBoss(1) end')(ns)
check(bool(qrows()), 'other SelectBoss calls keep the quest view')
raid = [k for k in ('OnyxiasLair', 'MoltenCore')][0]
go(ns, raid)
check(vis(F + '.c2') and not lua.eval('__find("퀘스트")') and vis(F + '.c2.title'), 'no tabs on a raid')
go(ns, 'WailingCavernsForever')
check(bool(qrows()), 'quest tab kept for the next dungeon')
lua.eval('function(ns) ns.SelectTab("crafting") end')(ns) if False else None
for t in lua.eval('function(ns) return ns.Data.TABS end')(ns).values():
    lua.eval('function(ns, k) ns.SelectTab(k) end')(ns, t['key'])
    if t['key'] != 'dungeons': check(not lua.eval('__find("보스")') or not lua.eval('__find("퀘스트")'), 'no tabs on ' + t['key'])
lua.eval('function(ns) ns.SelectTab("dungeons") end')(ns)
check(bool(qrows()), 'quest view restored with the dungeons tab')
lua.eval('function(ns) ns.GoTo({ key = "TheDeadminesForever", boss = 2 }) end')(ns)
check(vis(F + '.c2') and not qrows(), 'a search result opens the boss tab')

# 5. 모든 던전, 두 진영, 모든 직업: 오류 없이 그려지고 보상 이름이 맞는다
for side in ('Alliance', 'Horde'):
    lua.eval('function(s) UnitFactionGroup = function() return s end end')(side)
    # 진영이 바뀌는 일은 게임에 없으므로 새로 불러온다
    p2 = lua.table()
    for f in ('Labels.lua', os.path.join('Data', 'Quests.lua'), 'Quest.lua'): run(os.path.join(PLUGIN, f), 'x', p2)
    s = 1 if side == 'Alliance' else 2
    total = bad = 0
    for key in p2['Dungeons']:
        for cls in (1, 2, 3, 4, 5, 7, 8, 9, 11):
            lua.eval('function(c) UnitClass = function() return "", "", c end end')(cls)
            a, b, others = p2['Q']['Rows'](key, True)
            for i in list(a.values()) + list(b.values()) + [x for g in others.values() for x in g.values() if x != g['c']]:
                q = p2['Quests'][i]
                if q['s'] == 3 - s: bad += 1
                p = p2['Q']['Progress'](i)
                if p['total'] < 1 or p['current'] is None: bad += 1
                total += 1
        if cls == 11: print('    %-9s %-34s %2d' % (side, key, len(a)))
        if len(a) == 0: print('    (no quests)')
    check(bad == 0 and total > 1000, '%s: %d rows' % (side, total))
lua.eval('function() UnitFactionGroup = function() return "Alliance" end UnitClass = function() return "", "", 1 end end')()
# AtlasLoot 보상 줄과 이름이 이어지는가
miss = lua.eval('''function(p, AL) local t = {} for key, d in pairs(p.Dungeons) do local c = p.Compact.Data:GetContent(key)
  local names = {} for _, e in ipairs(c and c.items or {}) do if e.ExtraList then for k, rows in pairs(e) do if type(k) == "number" and type(rows) == "table" then
    for _, x in ipairs(rows) do if x[2] == "INV_Misc_Note_01" and type(x[4]) == "string" then names[x[4]] = true end end end end end end
  for _, l in pairs(d) do for _, i in ipairs(l) do names[p.Quests[i].n] = nil end end
  for nme in pairs(names) do t[#t + 1] = key..": "..nme end end return table.concat(t, "; ") end''')(pl, None)
check(miss == '', 'every AtlasLoot reward row has its quest (%s)' % miss[:300])

# 칸 너비 (Compact 1.2.12 의 창 크기 · 칸 경계 끌기): 탭·직업 버튼은 가운데 칸 안에 두 개씩, 내용 칸 너비가 바뀌면 다시 그림
r = lua.eval('''function(p, M)
  M.SelectDungeon("BlackfathomDeepsForever")
  p.SetMode("quest")
  local f = MiniAtlasLootCompactFrame
  local names, w = { "보스", "퀘스트", "내 직업", "모든 직업" }, {}
  for _, t in ipairs(names) do local b = __find(t) if b then rawset(b, "SetWidth", function(_, x) w[t] = x end) end end
  local function widths() local o = {} for i, t in ipairs(names) do o[i] = tostring(w[t]) end return table.concat(o, ",") end
  rawset(f.c2, "GetWidth", function() return 110 end)
  rawset(f.c3, "GetWidth", function() return 500 end)
  p.OnColumnsResized()
  local narrow = widths()
  rawset(f.c2, "GetWidth", function() return 300 end)
  p.OnColumnsResized()
  local wide = widths()
  local before = p.NeedsRefresh()
  rawset(f.c3, "GetWidth", function() return 400 end)
  p.OnColumnsResized()
  return { narrow = narrow, wide = wide, before = before, after = p.NeedsRefresh() } end''')(pl, lua.eval('MiniAtlasLootCompact'))
check(r['narrow'] == '47,47,47,47', 'narrow boss column: tabs and class buttons fit, two each (%s)' % r['narrow'])
check(r['wide'] == '76,76,112,112', 'wide column: full size buttons (%s)' % r['wide'])
check(not r['before'] and r['after'], 'detail is redrawn when its column width changes')

# 6. 옛 Compact (공개 안 됨): 오류 없이 안내만
lua.execute('__SAVE = MiniAtlasLootCompact MiniAtlasLootCompact = nil')
load_plugin(lua.table())
lua.eval('function() local f = __frames[#__frames] f.__scripts.OnEvent(f, "PLAYER_LOGIN") end')()
check('퀘스트 탭' in (lua.eval('__PRINT[#__PRINT]') or ''), 'old Compact: one message')
lua.execute('MiniAtlasLootCompact = __SAVE')

print('FAILED: %d' % len(fails) if fails else 'ALL OK')
sys.exit(1 if fails else 0)
