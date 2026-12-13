# Mini AtlasLoot Compact Quest Plugin

**Mini AtlasLoot Compact** 창에서 던전을 고르면 가운데 칸에 **[보스] [퀘스트]** 탭이 생깁니다.

- 던전에서 할 퀘스트를 한 목록으로: 완료, 반납 가능, 진행 중, 한 적 없음을 아이콘으로 표시
- 연퀘는 던전에서 하는 대표 퀘스트 한 줄로, 어디까지 했는지 `2/5` 처럼 표시. 순서 상관없이 할 수 있는 단계는 갈래(5-A, 5-B)로 묶음
- 퀘스트를 누르면 연퀘 단계, 시작·목표·반납 위치(누르면 지도에 표시), 보상 아이템, 경험치와 돈, 이어지는 퀘스트
- 내 진영 퀘스트만. [내 직업] [모든 직업] 선택
- "약" 이 붙은 경험치는 계산한 값으로, 실제와 몇 % 다를 수 있음

필요한 애드온: AtlasLoot Continued, **Mini AtlasLoot Compact 1.2.9 이상**. 신규 던전 퀘스트 일부는 NPC 위치가 아직 "미확인"입니다.

---

Adds **[Bosses] [Quests]** tabs to the middle column of **Mini AtlasLoot Compact** when a dungeon is selected.

- Every quest of the dungeon with its state: completed, ready to turn in, in progress, not started
- One row per quest chain, named after the quest done in the dungeon, with progress such as `2/5`. Steps that can be done in any order are grouped as branches (5-A, 5-B)
- Click a quest for its chain steps, where it starts, happens and ends (click to show on the map) its item rewards, experience and money, and follow-up quests
- Only quests for your faction; switch between "My class" and "All classes"
- Experience marked "about" is calculated and can be a few percent off

Requires AtlasLoot Continued and **Mini AtlasLoot Compact 1.2.9 or later**. Some NPC locations of new Forever quests are still marked "Not confirmed".

## Credits / License

GPL-3.0-or-later (see `LICENSE`).

- Classic quest data: pfQuest, Copyright (c) 2017-2021 Eric Mauser (Shagu), MIT License (`LICENSE-pfQuest.txt`)
- Forever quest data: Beester's Dungeon Maps by Beester (GPL-3.0) and NeedRoll by mikebvs (GPL-3.0), both generated from QuestieDB by the Questie team
- Experience by quest level: worked out from the recorded values in QuestieDB by the Questie team (GPL-3.0)
- Dungeon quest lists and rewards: AtlasLoot Continued (GPL v2), read from the installed addon

Unofficial; not affiliated with those projects.
