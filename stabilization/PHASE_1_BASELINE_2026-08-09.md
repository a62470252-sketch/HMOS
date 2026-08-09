# Phase 1 baseline — 2026-08-09

Статус: `EVIDENCE_BASELINE`<br>
Release: `BLOCKED`

## Роли существующих корней

| Корень | Текущая роль | Решение фазы 1 |
|---|---|---|
| `HMOS_RAW HMOS_SORTED` | смешанный workspace: документы, входные данные, эксперименты и результаты | оставить неизменённой доказательной и операционной копией; не синхронизировать массово |
| `HMOS_REPOSITORY` | существующий приватный source repository HMOS с общей историей `origin/main` | выбран каноническим target; изменять только через новый чистый worktree после защиты `.gitignore` |
| `HMOS_STABILIZATION` | новый чистый worktree ветки `codex/stabilization-20260809` от commit `5aab0c9` | использовать для reviewed import; не публиковать автоматически |
| внешний `HeroGenerator_v0.6.1_candidate` | единственная найденная рабочая копия массового генератора | сохранить source-only снимок; оригинал не перемещать и не удалять |

## Проверенные факты

- В текущем workspace 192 tracked-файла, 89 690 untracked-файлов и нет `.gitignore`.
- Tracked-слой чист, но локальная `main` и кэшированная `origin/main` не имеют общего предка.
- Относительно кэшированного remote-ref локальная история содержит 2 собственных коммита, remote-ref — 33 собственных коммита.
- Последнее известное локальное обновление `origin/main` произошло 2026-07-29; сетевой `fetch` в этой фазе не выполнялся.
- GitHub connector не видит старое имя приватного репозитория: это означает отсутствие текущего доступа через connector, а не отсутствие репозитория.
- В `HMOS_REPOSITORY` ветка `main` и кэшированная `origin/main` совпадают на `5aab0c9`; ahead/behind `0/0`, общий предок существует.
- Основной worktree `HMOS_REPOSITORY` не чист: один tracked `README.md` изменён, 1 844 файла untracked и 161 969 ignored. Его нельзя использовать для массового импорта.
- В worktree архивированного чата на ветке `codex/holstory-production-pipeline-20260809` обнаружено 9 modified и 75 untracked файлов. Их рабочее состояние сохранено отдельным rescue snapshot.
- Создан отдельный чистый worktree `HMOS_STABILIZATION` на ветке `codex/stabilization-20260809` от `5aab0c9`; существующие dirty worktrees не изменены.
- В новом worktree сначала усилен `.gitignore`, затем выборочно импортированы 365 файлов памяти, authority и rescue. Source/target SHA-256 совпадают для всех 365 файлов.
- Поскольку локальный Git использует `core.autocrlf=true`, добавлен `.gitattributes`: весь `stabilization/rescue/**` помечен `-text`, чтобы будущие checkout не меняли байты и не ломали manifest SHA-256.
- Активная версия генератора определяется `VERSION.json`/`VERSION.txt`: `9.2.9-deterministic-srgb-fast-bulk`.
- Рабочий preview существует, но Product Readiness заблокирован и подтверждённого release output нет.

## Почему текущий Git нельзя «починить на месте»

Обычный `pull`, merge несвязанных историй, `reset`, `clean` или `git add .` могут смешать разные поколения проекта, захватить закрытые данные и потерять происхождение файлов. До создания отдельного чистого контура эти команды запрещены.

## Уже защищено

- Долговременные правила безопасности и непрерывности — в корневом `AGENTS.md`.
- Текущие решения по данным, Group Profile, Media Master и геометрии — в `decisions/`, `profiles/` и `pipeline/`.
- Source-only HeroGenerator — в `stabilization/rescue/herogenerator-9.2.9-source/` с SHA-256 manifest.
- Незакоммиченное состояние worktree архивированного чата — в `stabilization/rescue/wt-pipeline-20260809/` с manifest на 84 файла.
- Три старых pipeline authority из архивированного worktree отличаются от текущих файлов. Они сохранены только как evidence и не могут перезаписывать текущие authority.
- Отсутствовавший `verify_full_face_source_wrap.py` найден в старой резервной копии и сохранён в `stabilization/rescue/recovered-source/`; размер и timestamp совпадают с заголовком активного `.pyc`. Статус — recovered candidate, не active.

## Следующая фаза

1. Разделить generator config на безопасный example и ignored local overlay без абсолютных путей.
2. Исправить синтаксический дефект кандидата preflight в активной копии, не изменяя evidence snapshot, и добавить тест.
3. Проверить каноническую копию на синтетическом fixture, затем на одной картине.

Ничего не удалено, не перемещено, не отправлено в GitHub и не опубликовано.
