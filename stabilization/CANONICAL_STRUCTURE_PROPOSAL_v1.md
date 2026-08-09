# Предложение канонической структуры v1

Статус: `SELECTED TARGET — NOT MIGRATED`

Эта структура предназначена для исходников и управленческой памяти. Исходные Excel/WB-выгрузки, картины, live-конфиги и массовые результаты остаются вне Git.

Каноническим target выбран существующий `HMOS_REPOSITORY`: его `main` имеет общую историю с кэшированной `origin/main` и состояние ahead/behind `0/0`. Новый независимый репозиторий не создаётся. Импорт должен выполняться через отдельный чистый worktree, потому что два существующих worktree содержат незакоммиченную работу.

```text
HMOS_REPOSITORY/
├─ AGENTS.md
├─ START_HERE.md
├─ CURRENT_STATE.md
├─ DATA_SOURCES.md
├─ CHANGELOG.md
├─ decisions/
├─ pipeline/
│  ├─ contracts/
│  ├─ tools/
│  └─ tests/
├─ generator/
│  ├─ src/
│  ├─ templates/
│  ├─ tools/
│  ├─ tests/
│  ├─ docs/
│  └─ config/examples/
├─ profiles/
│  ├─ accepted/
│  └─ examples/
├─ registry/
├─ HOLSTORY_AI_KNOWLEDGE/
├─ docs/
├─ development/
├─ release/
└─ artifacts/
   ├─ manifests/
   └─ qa/
```

## Правила структуры

- Существующие Master Registry в `registry/` не дублируются и не заменяются новым реестром.
- `HOLSTORY_AI_KNOWLEDGE/`, approved-документы и текущая governance-структура сохраняются.
- Generator templates сначала маркируются как `candidate`; Approved-статус требует отдельного решения.
- В Git допускаются только обезличенные config examples с placeholders.
- `outputs`, raw data, live configs, approval state и release renders не входят в source repository.
- Миграция выполняется копированием с хэш-проверкой. Старые корни не удаляются до доказанного паритета.

## Низкорисковая последовательность

1. Сохранить незакоммиченное состояние старого pipeline-worktree отдельным rescue snapshot — выполнено.
2. Создать чистый worktree и ветку стабилизации от `HMOS_REPOSITORY/main` — выполнено: `HMOS_STABILIZATION`, `codex/stabilization-20260809`.
3. Защитить `.gitignore` до импорта — выполнено в `HMOS_STABILIZATION`.
4. Импортировать память проекта и текущие authority; старые несовпадающие authority оставить evidence — выполнено выборочно, без staging/push.
5. Импортировать source-only генератор и manifest.
6. Перевести абсолютные пути в local overlay.
7. Выполнить синтетический тест, затем тест одной картины и сравнение хэшей/QA.
8. Только после паритета переключить `START_HERE.md` на новый корень.

Это предложение не разрешает массовое перемещение, удаление старых outputs или публикацию.
