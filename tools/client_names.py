"""게임이 저장해 둔 한국어 이름을 모은다 → tools/client_koKR.json (build_quests.py 가 읽는다)
  python tools/client_names.py      (게임을 끈 뒤에 하면 그동안 본 것까지 들어온다)
  Cache/WDB/koKR/*.wdb                    게임이 서버에서 받은 퀘스트·NPC·물체 (한국어 클라이언트)
  SavedVariables 의 NeedRoll, 이 플러그인   애드온이 게임에 물어 받은 이름 (번역이 아니라 게임의 대답)
지난번에 모은 것은 남긴다. 저장하는 것은 번호와 이름(퀘스트는 목표 글, 보상 아이템, 다음 퀘스트, 레벨·경험치 난이도·돈까지)뿐.
"""
import glob, json, os, re, struct, sys
from lupa.lua51 import LuaRuntime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get('WOW_DIR', r'D:\Game\BattleNet\World of Warcraft\_forever_')
OUT = os.path.join(HERE, 'client_koKR.json')
KO = re.compile('[가-힣]')

def wdb(name):
    """{번호: 내용} : 머리 24바이트, 그다음 (번호, 길이, 내용) 반복"""
    path = os.path.join(GAME, 'Cache', 'WDB', 'koKR', name)
    if not os.path.exists(path): return {}
    b, p, out = open(path, 'rb').read(), 24, {}
    while p + 8 <= len(b):
        i, n = struct.unpack_from('<II', b, p)
        if not i: break
        out[i] = b[p + 8:p + 8 + n]
        p += 8 + n
    return out

BITS = (9, 12, 12, 9, 10, 8, 10, 8, 11) # 글 길이: 제목, 목표, 설명, 지역, 초상 4개, 완료
def quest(b):
    """끝부분 = 길이 12바이트 + 글들. 길이의 합이 남은 크기와 꼭 맞는 곳을 찾는다"""
    for p in range(len(b) - 13, 0, -1):
        bits, n, at = int.from_bytes(b[p:p + 12], 'big'), [], 96
        for w in BITS:
            at -= w
            n.append(bits >> at & (1 << w) - 1)
        if n[0] and sum(n) == len(b) - p - 12:
            try:
                t = b[p + 12:].decode('utf-8')
                title = b[p + 12:p + 12 + n[0]].decode('utf-8')
                goal = b[p + 12 + n[0]:p + 12 + n[0] + n[1]].decode('utf-8')
            except UnicodeDecodeError: continue
            if KO.search(title): return title.strip(), goal.strip()

def rewards(b):
    """(다음 퀘스트, 보상 아이템). 4바이트 칸: 9 = 다음 퀘스트, 29부터 4칸마다 = 모두 주는 것 4개, 45부터 3칸마다 = 골라 받는 것 6개"""
    w = struct.unpack_from('<64I', b)
    return w[9], list(dict.fromkeys(w[k] for k in (*range(29, 45, 4), *range(45, 63, 3)) if w[k]))

def stats(b):
    """[퀘스트 레벨, 경험치 난이도 0~7, 경험치 배율, 돈(코퍼, 음수 = 내는 돈)]"""
    return [struct.unpack_from('<i', b, 8)[0], struct.unpack_from('<I', b, 40)[0], round(struct.unpack_from('<f', b, 44)[0], 3), struct.unpack_from('<i', b, 48)[0]]

cstr = lambda b, p: b[p:b.index(0, p)].decode('utf-8', 'replace') if 0 in b[p:] else ''
new = {'quests': {}, 'U': {}, 'O': {}}
extra = {'rewards': {}, 'next': {}, 'stats': {}}

# 애드온이 게임에 물어 저장한 것 (먼저 넣고, 게임 캐시가 덮어쓴다)
for path in glob.glob(os.path.join(GAME, 'WTF', 'Account', '*', 'SavedVariables', '*.lua')):
    base = os.path.basename(path)
    if base not in ('NeedRoll.lua', 'MiniAtlasLootCompactQuestPlugin.lua'): continue
    L = LuaRuntime(register_eval=False)
    L.execute('os, io, require, package, debug, python = nil')
    L.execute(open(path, encoding='utf-8').read())
    names = (L.globals().NeedRollDB or L.globals().MiniAtlasLootCompactQuestDB or {'names': None})['names']
    if not names or names['locale'] != 'koKR': continue
    for i, v in (names['quest'] or {}).items():
        old = new['quests'].get(i, ['', '']) # 두 애드온 중 한쪽이 비어 있어도 다른 쪽 것을 남긴다
        title, goal = (v[1], (v[2] or '').strip()) if base == 'NeedRoll.lua' else (v, '')
        new['quests'][i] = [title or old[0], goal or old[1]]
    for i, v in (names['goal'] or {}).items(): new['quests'][i] = [new['quests'].get(i, [''])[0], v.strip()]
    for i, v in (names['npc'] or {}).items(): new['U'][i] = v

for i, b in wdb('questcache.wdb').items():
    extra['next'][i], extra['rewards'][i] = rewards(b)
    extra['stats'][i] = stats(b)
    r = quest(b)
    if not r: continue
    goal = re.sub(r'(\$[Bb])+', ' ', r[1])
    if '$' in goal: goal = new['quests'].get(i, ['', ''])[1] # 개수 자리($1oa)가 남은 글 대신 게임이 채워 준 글
    new['quests'][i] = [r[0], goal]
for i, b in wdb('creaturecache.wdb').items(): new['U'][i] = cstr(b, 15)
for i, b in wdb('gameobjectcache.wdb').items(): new['O'][i] = cstr(b, 8)

data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'quests': {}, 'U': {}, 'O': {}}
for k, t in new.items():
    for i, v in t.items():
        if k == 'quests': # 빈 쪽은 지난번 것을 남긴다
            old = data[k].get(str(i), ['', ''])
            v = [v[0] or old[0], v[1] or old[1]]
        if KO.search(''.join(v)): data[k][str(i)] = v
for k, t in extra.items(): data.setdefault(k, {}).update({str(i): v for i, v in t.items()})
data = {k: dict(sorted(t.items(), key=lambda e: int(e[0]))) for k, t in data.items()}
json.dump(data, open(OUT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
print({k: len(t) for k, t in data.items()})
