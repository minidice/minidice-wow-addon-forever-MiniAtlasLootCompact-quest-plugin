# Mini AtlasLoot Compact Quest Plugin (폴더: MiniAtlasLootCompactQuestPulgin-Forever)

WoW Forever(Interface 16001)용. **Mini AtlasLoot Compact** 창의 가운데 칸에 [보스] [퀘스트] 탭을 붙인다. 퀘스트 탭: 가운데 = 던전 퀘스트(상태 아이콘 + 대표 퀘스트 이름 + 연퀘 진행), 오른쪽 = 연퀘 단계(접기/펼치기), 시작·목표·반납 위치(누르면 지도), 보상 아이템.

- 의존: MiniAtlasLootCompact (→ AtlasLoot Continued). 그 밖의 애드온은 쓰지 않는다 (사용자 결정 2026-12-13).
- Compact 저장소: `D:\Project\wowaddon\MiniAtlasLootCompact-Forever`. `Core.lua` 끝의 `_G.MiniAtlasLootCompact = ns` 한 줄이 있어야 한다. 없으면 안내 한 줄만 찍고 아무것도 하지 않는다.
- 게임 폴더(`D:\Game\BattleNet\World of Warcraft\_forever_\Interface\AddOns`)에는 복사해서 넣는다 (링크 아님). 두 애드온 다 고쳤으면 둘 다 복사.

## 구조
```
MiniAtlasLootCompactQuestPlugin/
  Labels.lua        문구 (한/영), ns.Compact
  Data/Quests.lua   생성 파일 (직접 수정 금지): ns.Dungeons, ns.Quests, ns.Places
  Quest.lua         상태, 연퀘 진행, 이름, 위치, 지도 핀, 보상 (화면 없음)
  UI.lua            탭, 목록, 내용, Compact 함수 감싸기
tools/forever_quests.json   ★ 신규 퀘스트 자료 (손으로 확인한 사실)와 던전별 추가 목록
tools/build_quests.py       생성기: python tools/build_quests.py <pfQuest 폴더>
tests/test.py               실제 Compact·AtlasLoot 파일로 시험: python tests/test.py
```

## 동작
- 줄 = 대표 퀘스트: 던전 목록의 퀘스트 중 다른 퀘스트의 선행이 아닌 것(`rows`). 선행인 것은 연퀘 단계(`steps`).
- 내 진영·내 직업 퀘스트만. 직업 퀘스트는 따로 묶는다.
- 상태: 완료 / 반납 가능 / 진행 중(앞 단계만 했어도) / 한 적 없음. 뒤 단계를 했으면 앞 단계는 한 것으로 본다.
- 선행이 여러 개면 모두 하는 것으로 본다. 하나만 하면 되는 것(`any`)은 하나만 센다. 대표 퀘스트 뒤로 이어지는 퀘스트(`f`)는 따로 보인다.
- 연퀘는 단계 전체를 보이고 단계마다 접고 펼친다. 기본은 지금 할 단계(한 적 없으면 첫 단계, 다 했으면 마지막)만 펼침. 던전 안은 이름만 쓰고 위치는 던전 밖만 (사용자 결정 2026-12-13).
- 지도는 `C_Map.OpenWorldMap` 으로만 연다 (Lua `OpenWorldMap` 은 taint → 전투 중 지도 막힘). Compact 창이 지도보다 위 층이라, 지도가 열린 동안만 창을 지도 바로 아래 층으로 내리고 지도를 닫으면 되돌린다 (`ns.UnderMap`).
- 반복 퀘스트는 게임이 완료로 기록하지 않아 "한 적 없음" 으로 보인다.
- 보상은 자료(`r`)에 있는 것을 쓴다. `r` 이 없는 퀘스트만 게임에서 AtlasLoot 의 던전 "Quest Rewards" 줄(글자 줄 = 영어 퀘스트 이름, `QuestRewards.lua`의 `INV_Misc_Note_01`)을 읽고, 없으면 게임 API.
- 화면: Compact 의 c2, c3, crumb 를 숨기고 같은 자리에 q2, q3, crumb. 공격대와 다른 탭에는 탭이 없다. 아이템 검색 중에는 Compact 화면.
- 칸 너비 (1.0.1, Compact 1.2.12 의 창 크기 · 칸 경계 끌기, 보스 칸 최소 110): c2·c3·q2·q3 의 OnSizeChanged → `ns.OnColumnsResized`. 탭(최대 76)·직업 버튼(최대 112)은 (c2 너비 - 16) / 2 로 줄임 (최소 36). c3 너비가 바뀌면 `dirty` → OnUpdate 가 0.3초 뒤 Refresh (퀘스트 내용 줄바꿈 `Wrap` 이 그릴 때 너비를 씀).

## 자료와 라이선스 (2026-12-13 부터 GPL-3.0-or-later)
- pfQuest (MIT, Eric Mauser/Shagu): 클래식 퀘스트와 한국어. `LICENSE-pfQuest.txt` 를 함께 배포한다. 커밋 104f356.
- Beester's Dungeon Maps 1.10.4 `Data/Quests.lua` (GPL-3.0): 신규 퀘스트와 Forever 에 맞춘 선행(하나만/모두)·NPC·좌표. QuestieDB 에서 만든 것. 클래식 퀘스트도 선행·레벨·NPC 는 이것이 우선.
- NeedRoll v2.5.4 (GPL-3.0): 던전별 퀘스트 번호, 물체 이름·좌표. 한국어 이름은 기계 번역 초안이라 쓰지 않는다.
- QuestieDB 는 GPLv3 로 바꾸는 중이며 옛 기여자 전원의 동의를 받은 것은 아니라고 스스로 적고 있다 (배포 전에 다시 볼 것).
- AtlasLoot Continued (GPL v2): 던전별 퀘스트 번호, 진영, 레벨.
- `tools/forever_quests.json`: 위 자료에 없는 몇 개만 쓰인다 (와우헤드에서 손으로 확인. 자동 대량 수집은 하지 않는다, 403).
- 복사하지 않는 것: Dungeon Quest Atlas (All Rights Reserved), Attune (허락 표시 없음), Forever Dungeon Loot (허락 표시 없음). 대조만.
- 다시 만들 때 두 애드온이 게임 폴더에 설치돼 있어야 한다.

- 한국어 이름 (사용자 결정 2026-12-13: 외부 번역보다 게임 자료): `python tools/client_names.py` 가 게임 캐시(`Cache/WDB/koKR`)와 애드온이 게임에 물어 저장한 이름을 `tools/client_koKR.json` 에 모은다 (지난 것은 남음). 게임은 끌 때 캐시를 저장하므로 **게임을 끈 뒤** 돌리고 `build_quests.py` 를 다시 돌리면 남은 것이 더 채워진다.
  빌드 끝에 "한국어 없음" 목록이 나온다. 게임 안에서는 `Q.Learn` 이 없는 퀘스트·NPC 이름을 물어 `MiniAtlasLootCompactQuestDB.names` 에 저장한다 (물체 이름은 물어볼 방법이 없음).

- 보상 아이템과 다음 퀘스트도 게임 캐시(questcache.wdb)에서 읽는다 (`client_names.py` rewards). AtlasLoot 보상과 4개만 다름 (합쳐서 씀). 캐시에 없는 퀘스트는 `r` 이 없고 화면에 "미확인": 퀘스트 탭을 열면 `Q.Learn` 이 불러오므로 게임을 끈 뒤 다시 모으면 채워진다.
- 순서 없는 단계는 `Q.Layout` 이 갈래로 나눈다 (5-A, 5-B1).

- **경험치**: questcache.wdb 칸(4바이트) 2 = 퀘스트 레벨, 10 = 난이도(0~7), 11 = 배율(실수), 12 = 돈(음수 = 내는 돈). 경험치 = `tools/xp_table.json`[레벨][난이도] × 배율. 표는 QuestieDB(GPL-3.0) xpDB-traces 의 실제 기록에서 얻었고 배율 1인 퀘스트 1,151개와 맞다. 배율이 있는 던전 퀘스트는 NeedRoll 의 확인된 값과 최대 4% 차이 → 화면에 "약". 게임(`GetQuestLogRewardXP`)이 값을 주면 그것을 쓴다. 6레벨 이상 높으면 80/60/50%, 최고 레벨은 0.
- NeedRoll 의 xp 값은 배율을 곱한 것과 안 곱한 것이 섞여 있어 쓰지 않는다.
- 직업 여러 개가 함께 하는 퀘스트(8989~8992)는 단계가 직업마다 달라 `Q.Rows` 가 직업별로 나눈다. `as`(직업 비트)를 Chain/Progress/Follow/BuildDetail 에 넘긴다.

- **미공개 퀘스트** (`forever_quests.json` closed → `off`): 화산 심장부 관련 7개. 게임이 자료를 주지 않고 Beester's 에도 없다 (화산 심장부가 아직 공개 전이라는 것은 사용자의 설명, 2026-12-13). 게임이 자료를 주면 빌드와 `Q.Closed` 가 저절로 푼다.

## 남은 일
1. 게임 안 확인: 탭 모양, 글자 폭, 아이콘, 지도 핀, 상태가 바뀔 때 갱신, 신규 퀘스트·NPC 의 한국어 이름 (게임이 알려 주는 이름. 모르면 영어).
