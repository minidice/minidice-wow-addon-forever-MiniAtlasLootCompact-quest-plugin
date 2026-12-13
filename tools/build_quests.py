"""MiniAtlasLootCompactQuestPlugin/Data/Quests.lua 생성.
  python tools/build_quests.py <pfQuest 폴더>     (github.com/shagu/pfQuest, MIT. db/ 가 들어 있는 폴더)
자료: pfQuest (클래식 퀘스트: 선행, 시작·반납 NPC, 좌표, 목표, 한/영 이름)
      + 설치된 Beester's Dungeon Maps 의 Data/Quests.lua (GPL-3.0, QuestieDB 의 Forever 자료: 신규 퀘스트와 Forever 에 맞춘 선행·NPC·좌표)
      + 설치된 NeedRoll 의 던전별 퀘스트 번호 (GPL-3.0)
      + tools/forever_quests.json (위 자료에 없는 신규 퀘스트, 손으로 확인)
      + tools/client_koKR.json (게임 클라이언트가 저장해 둔 한국어 이름. tools/client_names.py 로 모은다. 있으면 다른 한국어보다 우선)
      + 설치된 AtlasLoot Continued 의 던전 퀘스트 번호·진영·레벨 와 보상
"""
import json, os, re, sys
from lupa.lua51 import LuaRuntime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PF = sys.argv[1]
ADDONS = os.environ.get('ADDONS_DIR', r'D:\Game\BattleNet\World of Warcraft\_forever_\Interface\AddOns')
ADDON = os.path.join(HERE, '..', 'MiniAtlasLootCompactQuestPlugin')
OUT = os.path.join(ADDON, 'Data', 'Quests.lua')
# 필드 지역 (Quest.lua 의 AREA_MAP). 이 밖의 좌표(던전 안)는 쓰지 않는다
MAPS = {int(a) for a in re.findall(r'\[(\d+)\] = 14\d\d', open(os.path.join(ADDON, 'Quest.lua'), encoding='utf-8').read())}

L = LuaRuntime()
L.execute('pfDB=setmetatable({},{__index=function(t,k) local v=setmetatable({},{__index=function(a,b) local x={} rawset(a,b,x) return x end}) rawset(t,k,v) return v end})')
for f in ('quests', 'units', 'objects', 'items', 'enUS/quests', 'koKR/quests', 'enUS/units', 'koKR/units', 'enUS/objects', 'koKR/objects'):
    L.execute(open(os.path.join(PF, 'db', f + '.lua'), encoding='utf-8').read())
db = lambda k, s='data': L.eval('pfDB')[k][s]
Q, U, O, I = db('quests'), db('units'), db('objects'), db('items')
QT = {l: db('quests', l) for l in ('enUS', 'koKR')}
NAMES = {'U': {l: db('units', l) for l in ('enUS', 'koKR')}, 'O': {l: db('objects', l) for l in ('enUS', 'koKR')}}
J = json.load(open(os.path.join(HERE, 'forever_quests.json'), encoding='utf-8'))
NEW = {int(k): v for k, v in J['quests'].items()}
OWN = {'U': {int(k): v for k, v in J['npcs'].items()}, 'O': {int(k): v for k, v in J['objects'].items()}}
vals = lambda t: list(t.values()) if t else []

# Beester's Dungeon Maps: 퀘스트 = { 이름, 레벨, 최소 레벨, 진영, 목표, 시작 NPC, 시작 물체, 시작 아이템, 반납 NPC, 반납 물체,
#   선행(하나만), 선행(모두), 목표 아이템, 보상, 직업, 반복, 이어지는 퀘스트의 앞, 목표 몬스터, ... }
BDM = L.table()
L.eval('function(s, t) assert(loadstring(s))("x", t) end')(open(os.path.join(ADDONS, 'BeestersDungeonMaps', 'Data', 'Quests.lua'), encoding='utf-8').read(), BDM)
BQ, BN, BO, BI = BDM.Quests, BDM.NPCs, BDM.Objects, BDM.QuestItems

# NeedRoll: 던전별 퀘스트 번호 (붉은십자군 수도원, 혈투의 전장, 스트라솔름이 구역별로 나뉘어 있다)
NR_KEY = dict(RAGEFIRE='RagefireForever', HALL_OF_THANES='TheHallOfThanes', RUINS_OF_LORDAERON='RuinsOfLordaeron',
    WAILING_CAVERNS='WailingCavernsForever', DEADMINES='TheDeadminesForever', SHADOWFANG='ShadowfangKeepForever',
    BLACKFATHOM='BlackfathomDeepsForever', STOCKADE='TheStockadeForever', EXCAVATION_SITE_WETLANDS='ExcavationSiteWetlands',
    GNOMEREGAN='GnomereganForever', RAZORFEN_KRAUL='RazorfenKraulForever', SM_GRAVEYARD='ScarletMonasteryGraveyardForever',
    CITY_OF_DALARAN='CityOfDalaran', SM_LIBRARY='ScarletMonasteryLibraryForever', SM_ARMORY='ScarletMonasteryArmoryForever',
    SM_CATHEDRAL='ScarletMonasteryCathedralForever', THE_DROWNED_CITY='TheDrownedCity', RAZORFEN_DOWNS='RazorfenDownsForever',
    KROLDOK_STRONGHOLD='KroldokStronghold', ULDAMAN='UldamanForever', ZULFARRAK="Zul'FarrakForever", MARAUDON='MaraudonForever',
    ALCAZ_PRISON='AlcazPrison', SUNKEN_TEMPLE="TheTempleOfAtal'HakkarForever", BRD='BlackrockDepthsForever',
    LBRS='LowerBlackrockSpireForever', UBRS='UpperBlackrockSpireForever', DM_EAST='DireMaulEastForever', BLACKMAW_HOLD='BlackmawHold',
    DM_WEST='DireMaulWestForever', DM_NORTH='DireMaulNorthForever', SCHOLOMANCE='ScholomanceForever',
    STRAT_LIVE='StratholmeLivingForever', STRAT_UNDEAD='StratholmeUndeadForever', SHAPERS_TERRACE='ShapersTerrace')
NR = {}
for key, body in re.findall(r'RegisterQuests\("(\w+)", \{(.*?)\n\}\)', open(os.path.join(ADDONS, 'NeedRoll', 'Data', 'Quests.lua'), encoding='utf-8').read(), re.S):
    NR[NR_KEY[key]] = [int(x) for x in re.findall(r'\n    \{ id = (\d+)', body) if not (BQ[int(x)] and BQ[int(x)][16])] # 반복 퀘스트는 뺀다

# NeedRoll: 물체 이름과 좌표 (번호가 음수)
nr_src = ''.join(open(os.path.join(ADDONS, 'NeedRoll', 'Data', f), encoding='utf-8').read() for f in ('Quests.lua', 'Chains.lua'))
NR_OBJ = {int(i): n for n, i in re.findall(r'(?:giver|turnIn|name) = "((?:[^"\\]|\\.)*)", (?:giverNpc|turnInNpc|npc) = -(\d+)', nr_src)}
NR_POS = {int(i): (int(m), float(x), float(y)) for i, m, x, y in re.findall(r'\[-(\d+)\] = \{ (\d+), ([\d.]+), ([\d.]+)', nr_src)}

AL, alq = {}, {}
src = open(os.path.join(ADDONS, 'AtlasLootContinued_DungeonsAndRaids', 'data-forever-quests.lua'), encoding='utf-8').read()
AL_R = {int(i): [int(x) for x in re.findall(r'\d+', r)] for i, r in re.findall(r'\{(\d+), "(?:[^"\\]|\\.)*", \d, \d+, \{([^}]*)\}', src)} # 보상
# 던전 밖 퀘스트의 보상 (아이템 → 퀘스트)
for item, body in re.findall(r'^\[(\d+)\] = \{(.*)\},', open(os.path.join(ADDONS, 'AtlasLootContinued_Data', 'source-forever-quest.lua'), encoding='utf-8').read(), re.M):
    for i in re.findall(r'\{(\d+), "', body):
        if int(item) not in AL_R.setdefault(int(i), []): AL_R[int(i)].append(int(item))
for key, body in re.findall(r'\["([^"]+)"\] = \{\n(.*?)\n\},', src, re.S):
    AL[key] = []
    for i, name, side, lvl in re.findall(r'\{(\d+), "((?:[^"\\]|\\.)*)", (\d), (\d+)', body):
        AL[key].append(int(i))
        alq[int(i)] = (re.sub(r'\\(.)', r'\1', name), int(side), int(lvl))

places, warn = {}, []
def place(kind, pid):
    """('U' NPC | 'O' 물체, 번호) 를 places 에 넣고 키를 돌려준다. d = 좌표 없음(던전 안)"""
    k = kind + str(pid)
    if k in places: return k
    b = (BN if kind == 'U' else BO)[pid]
    c = b and b[6 if kind == 'U' else 2]
    if c and c[1] not in (1414, 1415): # 대륙 지도의 좌표는 쓰지 않는다
        p = {'n': b[1], 'm': c[1], 'x': round(c[2] * 100, 1), 'y': round(c[3] * 100, 1)}
        ko = NAMES[kind]['koKR'][pid]
        if ko and ko != b[1]: p['k'] = ko
        places[k] = p
        return k
    n = OWN[kind].get(pid)
    if n:
        p = {'n': n[0]}
        ko = NAMES[kind]['koKR'][pid]
        if ko and ko != n[0]: p['k'] = ko
        if n[1] == 'dungeon': p['d'] = True
        elif n[1]:
            p['a'] = n[1]
            if len(n) > 2 and n[2] is not None: p['x'], p['y'] = n[2], n[3]
            if len(n) > 4: p['sub'] = n[4]
        places[k] = p
        return k
    d = (U if kind == 'U' else O)[pid]
    en, ko = NAMES[kind]['enUS'][pid], NAMES[kind]['koKR'][pid]
    if kind == 'O' and not d and not b and pid in NR_OBJ:
        p = {'n': NR_OBJ[pid]}
        if pid in NR_POS: p.update(zip('mxy', NR_POS[pid]))
        else: p['d'] = True
        places[k] = p
        return k
    if not d and not b: warn.append('%s 장소 자료 없음' % k)
    en = en or (b and b[1])
    p = {'n': en} # 이름을 모르면 없음
    if ko and ko != en: p['k'] = ko
    coords = [c for c in vals(d['coords'] if d else None) if c[3] in MAPS]
    if coords: p.update(x=coords[0][1], y=coords[0][2], a=coords[0][3])
    else: p['d'] = True
    places[k] = p
    return k

def ref(v):
    """시작/반납 장소 하나 (좌표 있는 것 우선)"""
    if not v: return None
    for kind in 'UO':
        keys = [place(kind, i) for i in vals(v[kind])]
        keys.sort(key=lambda k: 'd' in places[k])
        if keys: return keys[0]
    ids = vals(v['I'])
    return 'I%d' % ids[0] if ids else None

def dropper(it):
    """아이템을 가장 잘 떨구는 NPC·물체"""
    if str(it) in J['drops']: return place('U', J['drops'][str(it)])
    s, b = I[it], BI[it]
    best = [(kind, i, c) for kind in 'UO' if s and s[kind] for i, c in s[kind].items()]
    best.sort(key=lambda b: -b[2])
    if best: return place(best[0][0], best[0][1])
    for kind, ids in (('U', vals(b[2])), ('O', vals(b[3]))) if b else ():
        if ids: return place(kind, ids[0])

def targets(obj):
    """목표 위치 (최대 4): 처치 대상, 물체, 아이템은 가장 잘 떨구는 것"""
    out = []
    if not obj: return out
    for kind in 'UO':
        out += [place(kind, i) for i in vals(obj[kind]) if i > 0]
    out += [d for d in map(dropper, vals(obj['I'])) if d]
    return list(dict.fromkeys(out))[:4]

def npc_side(refs):
    """시작·반납 NPC 가 모두 한 진영이면 그 진영"""
    s = set()
    for v in refs:
        for kind, t in (('U', U), ('O', O)):
            for i in vals(v[kind]) if v else []:
                s.add((t[i] and t[i]['fac']) or '')
    return {('A',): 1, ('H',): 2}.get(tuple(s), 0)

def bref(npcs, objs, items):
    """Beester's 자료의 시작/반납 하나 (좌표 있는 것 우선)"""
    keys = [place('U', n) for n in vals(npcs)] + [place('O', n) for n in vals(objs)]
    keys.sort(key=lambda k: 'd' in places[k])
    return keys[0] if keys else 'I%d' % items[1] if items and items[1] else None

quests = {}
def add(i):
    if i in quests: return True
    q, n, b = Q[i], NEW.get(i), BQ[i]
    if not (q or n or b):
        warn.append('%d 자료 없음' % i)
        return False
    al = alq.get(i)
    e, pre, any_ = {}, [], []
    if q: # 클래식: pfQuest (한국어)
        en, ko = QT['enUS'][i], QT['koKR'][i]
        race = q['race'] or 0
        e.update(n=en['T'] if en else '#%d' % i, m=q['min'], c=q['class'], b=ref(q['start']), e=ref(q['end']),
                 s=1 if race and not race & 178 else 2 if race and not race & 77 else npc_side([q['start'], q['end']]))
        if ko and ko['T'] and ko['T'] != e['n']: e['k'] = ko['T']
        if en and en['O']: e['o'] = en['O']
        if ko and ko['O'] and ko['O'] != e.get('o'): e['ko'] = ko['O']
        e['t'] = targets(q['obj'])
        pre = vals(q['pre'])
    if n: # 손으로 확인한 것
        e.update(n=n['n'], s=n['s'], m=n.get('m'), c=n.get('c'), gap=n.get('gap'))
        for k, out in (('start', 'b'), ('end', 'e')):
            v = n.get(k)
            if isinstance(v, int): e[out] = place('U', v)
            elif v == 'dungeon': e[out] = 'D'
            elif v:
                kind, pid = v.split(':')
                e[out] = place('O', int(pid)) if kind == 'object' else 'I' + pid
        pre = n.get('pre', [])
    if al: e.update(n=al[0], s=al[1], m=al[2] or e.get('m'))
    if b: # Forever 에 맞춘 자료가 있으면 그것이 우선
        e['s'] = {'A': 1, 'H': 2}.get(b[4], 0)
        if not al: e['n'] = b[1]
        e['m'] = b[3] or e.get('m')
        e['c'] = b[15] or e.get('c')
        e['b'] = bref(b[6], b[7], b[8]) or e.get('b')
        e['e'] = bref(b[9], b[10], None) or e.get('e')
        e.pop('gap', None)
        if not q:
            if b[5]: e['o'] = b[5]
            t = [place('U', u) for u in vals(b[18]) if not (BN[u] and BN[u][1] or '[DNT]').startswith('[DNT]')]
            t += [d for d in map(dropper, vals(b[13])) if d]
            e['t'] = list(dict.fromkeys(t))[:4]
        if vals(b[11]) or vals(b[12]) or not q: # 선행: 하나만 하면 되는 것, 모두 하는 것
            any_, pre = sorted(vals(b[11])), sorted(vals(b[12]))
            if len(any_) == 1: any_, pre = [], any_ + pre
    if str(i) in J['sides']: e['s'] = J['sides'][str(i)]
    e['n'] = e['n'].strip()
    if (e.get('b') or '').startswith('I'): e['bd'] = dropper(int(e['b'][1:]))
    quests[i] = e
    e['p'] = [p for p in pre if p > 0 and p != i and add(p)]
    e['any'] = [p for p in any_ if p > 0 and p != i and add(p)]
    return True

def ancestors(i, seen=None):
    seen = set() if seen is None else seen
    for p in quests[i]['p'] + quests[i]['any']:
        if p not in seen:
            seen.add(p)
            ancestors(p, seen)
    return seen

dungeons = {}
for key in sorted(set(AL) | set(J['extra'])):
    ids = [i for i in dict.fromkeys(AL.get(key, []) + J['extra'].get(key, []) + NR.get(key, [])) if add(i)]
    inner = set().union(*[ancestors(i) for i in ids])
    rows = [i for i in ids if i not in inner]
    rows.sort(key=lambda i: (quests[i].get('m') or 99, quests[i]['n'], i))
    dungeons[key] = (rows, sorted(i for i in ids if i in inner))

def lua(v):
    if v is True: return 'true'
    if isinstance(v, (int, float)): return '%g' % v
    if isinstance(v, str): return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\r', '').replace('\n', ' ') + '"'
    if isinstance(v, list): return '{' + ','.join(lua(x) for x in v) + '}'
    return '{' + ','.join('%s=%s' % (k, lua(x)) for k, x in v.items() if x not in (None, [], '') or k == 'r' and x == []) + '}'

HEAD = '''-- GENERATED by tools/build_quests.py. 직접 고치지 말 것.
-- Classic quest data: pfQuest, Copyright (c) 2017-2021 Eric Mauser (Shagu), MIT License (LICENSE-pfQuest.txt).
-- Dungeon quest numbers, sides and levels: AtlasLoot Continued (GPL v2).
-- Forever quest data: Beester's Dungeon Maps (GPL-3.0) and NeedRoll (GPL-3.0), both from QuestieDB's Forever data;
-- Korean names: the game client's own data (tools/client_names.py), then pfQuest.
-- a few quests checked by hand (tools/forever_quests.json).
local _, ns = ...
-- rows = 대표 퀘스트, steps = 같은 던전에서 하는 연퀘 단계
ns.Dungeons = {
'''
MID = '''}
-- n/k 이름(영/한), s 진영(1 얼라이언스, 2 호드, 0 둘 다), m 최소 레벨, c 직업 비트, b 시작, bd 시작 아이템을 주는 곳, e 반납, o/ko 목표(영/한), t 목표 위치, p 선행, any 선행 중 하나만, f 이어지는 퀘스트 (순서대로), r 보상 아이템 (r 이 없으면 모름), l 퀘스트 레벨, x 경험치 (그 레벨에서, 대략), g 돈 (코퍼, 음수 = 내는 돈), off 아직 공개되지 않음, gap 앞에 확인 못 한 단계
-- 장소: m 지도(uiMapID) 또는 a 지역, x/y 좌표(%), d 던전 안.  장소 키: U NPC, O 물체 (ns.Places), I 아이템, D 던전 안
ns.Quests = {
'''
os.makedirs(os.path.dirname(OUT), exist_ok=True)
# 대표 퀘스트를 끝낸 뒤 이어지는 퀘스트 (f). 이미 어느 던전 목록의 연퀘에 들어 있는 것은 뺀다
listed = {i for rows, steps in dungeons.values() for i in rows + steps}
listed |= {a for i in listed for a in ancestors(i)}
# 이어지는 퀘스트의 이어지는 퀘스트까지 끝까지 따라간다. 자료: Beester's, 게임 자료의 "다음 퀘스트", 둘 다 없으면 이것만 선행으로 하는 클래식 퀘스트
CLOSED = json.load(open(os.path.join(HERE, 'forever_quests.json'), encoding='utf-8'))['closed']
XP = json.load(open(os.path.join(HERE, 'xp_table.json'), encoding='utf-8'))
client = json.load(open(os.path.join(HERE, 'client_koKR.json'), encoding='utf-8'))
after, after_pf = {}, {}
for f in sorted(BQ):
    for i in vals(BQ[f][17]): after.setdefault(i, []).append(f)
for i, f in client['next'].items():
    if f: after.setdefault(int(i), []).append(f)
for f in sorted(Q):
    pre = vals(Q[f]['pre'])
    if len(pre) == 1 and f not in (7478, 7479, 7480): after_pf.setdefault(pre[0], []).append(f) # 7478~7480 은 반복하는 성서 교환
def follow(i):
    out, todo = [], [i]
    while todo and len(out) < 10:
        a = todo.pop(0)
        for f in dict.fromkeys(after.get(a) or after_pf.get(a, [])):
            if f in out or f in listed or f == i or BQ[f] and (BQ[f][16] or BQ[f][1] == 'REUSE ME') or not add(f): continue
            out.append(f)
            todo.append(f)
    return out
for i in sorted({i for rows, steps in dungeons.values() for i in rows}):
    quests[i]['f'] = follow(i)

# 한국어는 게임 클라이언트가 가진 이름이 우선
for i, e in quests.items():
    title, goal = client['quests'].get(str(i), ('', ''))
    if title: e['k'] = title
    if goal: e['ko'] = goal
    # 보상: 게임 자료 + AtlasLoot. 게임 자료가 없으면 Beester's. 아무 데도 없으면 r 없음 (모름), 보상이 없는 것이 확실하면 r = {}
    r = client['rewards'].get(str(i), vals(BQ[i][14]) if BQ[i] else []) + AL_R.get(i, [])
    if r or str(i) in client['rewards']: e['r'] = list(dict.fromkeys(r))
    # 경험치 = 표[레벨][난이도] × 배율. 표(xp_table.json)는 Questie 가 모은 실제 기록에서 얻었다
    if str(i) in client['stats']:
        level, rank, mult, money = client['stats'][str(i)]
        if 1 <= level <= 60 and rank <= 7:
            x = XP[str(level)][rank - 1] * mult if rank else 0
            e['l'], e['x'] = level, int(x + 25) // 50 * 50 if x > 1000 else round(x)
        e['g'] = money
    elif i in CLOSED: e['off'] = 1 # 아직 공개되지 않은 것으로 보임. 게임이 자료를 주기 시작하면 빠진다
for k, p in places.items():
    if client[k[0]].get(k[1:]): p['k'] = client[k[0]][k[1:]]

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(HEAD)
    for k, (rows, steps) in dungeons.items():
        f.write('[%s]={rows=%s,steps=%s},\n' % (lua(k), lua(rows), lua(steps)))
    f.write(MID)
    for i in sorted(quests): f.write('[%d]=%s,\n' % (i, lua(quests[i])))
    f.write('}\nns.Places = {\n')
    for k in sorted(places): f.write('%s=%s,\n' % (k, lua(places[k])))
    f.write('}\n')

for i in quests:
    if (quests[i].get('b') or '').startswith('I'): print('아이템 시작', i, quests[i]['n'], quests[i]['b'], quests[i].get('bd') and places[quests[i]['bd']])
for k, (rows, steps) in dungeons.items(): print('%-36s 대표 %2d  단계 %2d' % (k, len(rows), len(steps)))
print('퀘스트 %d, 장소 %d, %d KB' % (len(quests), len(places), os.path.getsize(OUT) // 1024))
new = [i for i in quests if i in NEW]
print('신규 %d: 시작 미확인 %d, 반납 미확인 %d' % (len(new), sum(not quests[i].get('b') for i in new), sum(not quests[i].get('e') for i in new)))
for w in warn: print('!', w)
print('보상: 있음 %d, 없음 %d, 모름 %d' % (sum(bool(e.get('r')) for e in quests.values()), sum(e.get('r') == [] for e in quests.values()), sum('r' not in e for e in quests.values())))
for i in quests:
    if quests[i].get('f'): print('이어짐', i, quests[i].get('k'), '→', [(f, quests[f].get('k') or quests[f]['n'], len(quests[f].get('r', []))) for f in quests[i]['f']])
print('한국어 없음: 퀘스트', [(i, e['n']) for i, e in quests.items() if not e.get('k')])
print('한국어 없음: 장소', [(k, p.get('n')) for k, p in places.items() if not p.get('k')])
for i in quests:
    if len(ancestors(i)) > 14: print('긴 연퀘', i, quests[i]['n'], len(ancestors(i)))

# 확인용: 시작·반납 NPC 인데 좌표가 없는 것 (게임에서는 "던전 안")
for k in sorted({quests[i].get(w) for i in quests for w in 'be'} - {None}):
    if k in places and places[k].get('d') and not (int(k[1:]) in OWN['U']): print('좌표 없음', k, places[k]['n'], [i for i in quests if k in (quests[i].get('b'), quests[i].get('e'))][:4])
