<!-- CurseForge
Name: Mini AtlasLoot Compact Quest Plugin
Summary: Adds a quest tab to Mini AtlasLoot Compact on WoW Forever: every dungeon quest with its full chain, your progress, map locations, item rewards, XP and money. Korean and English.
Summary (한국어): Mini AtlasLoot Compact 에 퀘스트 탭을 더합니다. 던전별 퀘스트와 연퀘 전체, 진행 상황, 지도 위치, 보상 아이템, 경험치와 돈을 한 화면에서. 한국어·영어 지원.
Categories: Quests & Leveling (main), Boss Encounters
License: GNU General Public License version 3 (GPLv3)
Relations > Required Dependency: Mini AtlasLoot Compact, AtlasLoot Continued
이 주석은 빼고 아래 본문만 붙여 넣습니다.
-->

# Mini AtlasLoot Compact Quest Plugin

**던전에 가기 전에, 할 퀘스트를 한 화면에서.**

[Mini AtlasLoot Compact](https://github.com/minidice/wow-addon-forever-MiniAtlasLootCompact) 창에 `보스` · `퀘스트` 탭을 더하는 WoW Forever 용 플러그인입니다.
던전을 고르고 `퀘스트` 탭을 누르면 그 던전의 퀘스트와 연퀘 전체, 내 진행 상황, 위치, 보상이 나옵니다.

> **꼭 필요한 애드온**: **Mini AtlasLoot Compact 1.2.9 이상**, [AtlasLoot Continued](https://www.curseforge.com/wow/addons/atlasloot-continued)
>
> 비공식 애드온입니다. AtlasLoot Continued 와 아래 출처의 애드온 제작자들과 관계없습니다.

## 주요 기능

- **던전별 퀘스트 목록**: 던전 35곳의 퀘스트 약 340개. Forever 신규 던전도 들어 있습니다. 완료 · 반납 가능 · 진행 중 · 한 적 없음을 아이콘으로 구분합니다.
- **연퀘 전체 보기**: 던전 밖에서 시작하는 앞 단계부터 순서대로 보여 주고, `3/10` 처럼 어디까지 했는지 표시합니다. 단계마다 펼치고 접을 수 있습니다.
- **순서 없는 단계는 갈래로**: 함께 진행해도 되는 단계는 `5-A`, `5-B` 로 묶고, 지금 받을 수 있는 단계에는 `받을 차례` 가 붙습니다.
- **위치**: 시작 · 목표 · 반납 위치를 보여 줍니다. 누르면 지도가 열리고 핀이 찍힙니다.
- **보상**: 보상 아이템과 경험치, 돈을 보여 줍니다. 연퀘 전체 합계와, 던전 퀘스트 뒤에 이어지는 퀘스트의 보상도 나옵니다.
- **내 직업 / 모든 직업**: 내가 할 수 있는 퀘스트만 보거나, 다른 직업의 퀘스트까지 볼 수 있습니다.

## 사용법

1. `/alk` 로 Mini AtlasLoot Compact 창을 엽니다.
2. 던전을 고르고 가운데 칸 위의 `퀘스트` 탭을 누릅니다.
3. 퀘스트를 누르면 오른쪽에 연퀘와 보상이 나옵니다.

## 알아 두세요

- 내 진영의 퀘스트만 나옵니다.
- `약` 이 붙은 경험치는 계산한 값이라 실제와 몇 % 다를 수 있습니다. 게임이 정확한 값을 알려 주면 그 값이 나옵니다.
- 반복 퀘스트는 게임이 완료로 기록하지 않아 `한 적 없음` 으로 보일 수 있습니다.
- 신규 퀘스트 일부는 위치가 `미확인` 입니다. 화산 심장부와 이어진 퀘스트처럼 아직 공개되지 않은 것으로 보이는 퀘스트는 `미공개` 로 표시합니다.
- 공격대 화면에는 퀘스트 탭이 없습니다.

## 지원 언어

- **한국어 클라이언트**: 화면 문구와 퀘스트 · NPC 이름이 한국어입니다. 이름은 게임 자료를 우선으로 씁니다. 일부 물체 이름은 영어로 나올 수 있습니다.
- **그 밖의 클라이언트**: 화면 문구와 자료가 영어입니다. 퀘스트 이름은 게임이 알려 주면 클라이언트 언어로 나옵니다.

## 설치

1. [AtlasLoot Continued](https://www.curseforge.com/wow/addons/atlasloot-continued) 와 **Mini AtlasLoot Compact 1.2.9 이상**을 설치합니다.
2. `MiniAtlasLootCompactQuestPlugin` 폴더를 `World of Warcraft\_forever_\Interface\AddOns\` 에 넣습니다.

플러그인을 지워도 Mini AtlasLoot Compact 는 그대로 쓸 수 있습니다.

## 출처와 라이선스

이 애드온은 **GPL-3.0-or-later** 로 배포합니다. 소스: [GitHub](https://github.com/minidice/minidice-wow-addon-forever-MiniAtlasLootCompact-quest-plugin)

- 클래식 퀘스트 자료: **pfQuest** (Eric Mauser / Shagu), MIT
- Forever 퀘스트 자료: **Beester's Dungeon Maps** (Beester), **NeedRoll** (mikebvs), GPL-3.0. 둘 다 Questie 팀의 **QuestieDB** 에서 만든 자료입니다.
- 레벨별 경험치: **QuestieDB** (Questie 팀), GPL-3.0
- 던전 퀘스트 목록과 보상: **AtlasLoot Continued** (Okrah, Lag and contributors), GPL v2
- World of Warcraft 는 Blizzard Entertainment 의 상표입니다.

틀린 정보를 찾으시면 퀘스트 이름과 함께 알려 주세요.

---

# Mini AtlasLoot Compact Quest Plugin

**Every quest for the dungeon you are about to run, on one screen.**

A WoW Forever plugin that adds `Bosses` and `Quests` tabs to the [Mini AtlasLoot Compact](https://github.com/minidice/wow-addon-forever-MiniAtlasLootCompact) window.
Pick a dungeon, click `Quests`, and see its quests with their whole chains, your progress, places and rewards.

> **Required**: **Mini AtlasLoot Compact 1.2.9 or later** and [AtlasLoot Continued](https://www.curseforge.com/wow/addons/atlasloot-continued)
>
> Unofficial addon, not affiliated with AtlasLoot Continued or the authors of the addons credited below.

## Features

- **Quests by dungeon**: about 340 quests in 35 dungeons, including the new Forever dungeons. Icons show completed, ready to turn in, in progress and not started.
- **Whole quest chains**: every step in order, from the first one out in the world, with your progress such as `3/10`. Expand or collapse each step.
- **Steps in any order are grouped**: steps you can do side by side are shown as branches (`5-A`, `5-B`), and the ones you can pick up now say `Available`.
- **Places**: where each quest starts, happens and ends. Click one to open the map with a pin.
- **Rewards**: items, experience and money, the total for the whole chain, and the rewards of follow-up quests.
- **My class / All classes**: only the quests you can do, or those of other classes too.

## How to use

1. Open the Mini AtlasLoot Compact window with `/alk`.
2. Pick a dungeon and click the `Quests` tab above the middle column.
3. Click a quest to see its chain and rewards on the right.

## Good to know

- Only quests for your faction are listed.
- Experience marked `about` is calculated and can be a few percent off. When the game provides the exact value, that is shown instead.
- The game does not record repeatable quests as completed, so they may show as `Not started`.
- Some places of new quests are still `Not confirmed`. Quests that do not seem to be released yet, such as those tied to Molten Core, are marked `Not released`.
- Raid pages have no quest tab.

## Languages

- **Korean client**: the interface, quest names and NPC names are in Korean, taken from the game's own data first. A few object names may be in English.
- **Any other client**: the interface and data are in English. Quest names follow your client language when the game provides them.

## Installation

1. Install [AtlasLoot Continued](https://www.curseforge.com/wow/addons/atlasloot-continued) and **Mini AtlasLoot Compact 1.2.9 or later**.
2. Put the `MiniAtlasLootCompactQuestPlugin` folder in `World of Warcraft\_forever_\Interface\AddOns\`.

Mini AtlasLoot Compact keeps working on its own if you remove this plugin.

## Credits and license

Released under **GPL-3.0-or-later**. Source: [GitHub](https://github.com/minidice/minidice-wow-addon-forever-MiniAtlasLootCompact-quest-plugin)

- Classic quest data: **pfQuest** (Eric Mauser / Shagu), MIT
- Forever quest data: **Beester's Dungeon Maps** (Beester) and **NeedRoll** (mikebvs), GPL-3.0, both generated from **QuestieDB** by the Questie team
- Experience by level: **QuestieDB** (Questie team), GPL-3.0
- Dungeon quest lists and rewards: **AtlasLoot Continued** (Okrah, Lag and contributors), GPL v2
- World of Warcraft is a trademark of Blizzard Entertainment.

Found something wrong? Please report it with the quest name.
