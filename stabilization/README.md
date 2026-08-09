# Стабилизация HMOS / HOLSTORY

Статус: `PHASE_4_BINDING_FORMAT_CONTRACT_COMMITTED_LOCAL / RELEASE_BLOCKED`<br>
Дата начала: 2026-08-09

Этот каталог фиксирует безопасную исходную точку проекта. Он не объявляет текущий хаотичный workspace каноническим репозиторием и не разрешает Release.

## Текущее состояние стабилизации

1. Выбран канонический Git-контур и отдельная локальная stabilization-ветка;
   старые рабочие корни остаются evidence и не очищаются массово.
2. Immutable rescue и его SHA-256 manifests сохранены byte-exact и защищены
   отдельными проверками.
3. Base-конфиги, binding-план, physical-format handoff и точный SKU-план `10+1`
   существуют только в fail-closed/no-write режиме; Release не разрешён.
4. Следующий безопасный этап — pure exact-cm geometry authority и отдельное
   доказательство source-wrap до любого renderer unlock.

## Артефакты

- `PHASE_1_BASELINE_2026-08-09.md` — факты, границы и блокеры.
- `PHASE_1_INVENTORY_v1.0.json` — машинно-читаемый baseline корней, Git и rescue.
- `CANONICAL_STRUCTURE_PROPOSAL_v1.md` — предлагаемая структура; пока не миграция.
- `KNOWN_GAPS.md` — обнаруженные дефекты и условия их исправления.
- `PHASE_3_CONFIG_BINDING_SKU_PLAN_2026-08-09.md` — границы проверенных
  base-конфигов, binding-плана и точного SKU-плана `10+1`.
- `PHASE_4_BINDING_FORMAT_CONTRACT_2026-08-09.md` — безопасная передача
  pinned binding facts и числовой physical format в активный генератор без
  разблокировки renderer/geometry/Release.
- `PROPOSED_GITIGNORE_ADDITIONS_v1.txt` — правила для review перед импортом.
- `rescue/README.md` — правила аварийного снимка генератора.
- `rescue/herogenerator-9.2.9-source/` — изолированная копия исходников и candidate-шаблонов.
- `scripts/New-GeneratorSourceSnapshot.ps1` — воспроизводимая процедура создания снимка.

## Запрещено в этой фазе

- `git add .`, `pull`, `reset`, `clean` и принудительное объединение историй;
- публикация live-конфигов, ключей, токенов, исходных Excel/WB-выгрузок и пользовательских данных;
- удаление или массовое перемещение старых файлов;
- массовый рендер, WB upload и формирование Release-пакета.

Следующий этап не разблокирует renderer автоматически: сначала должны быть
разделены и проверены exact-cm source partition, физическая глубина изделия и
visual-QA boundary.

Выбранный контур: `HMOS_REPOSITORY`; рабочая ветка: `HMOS_STABILIZATION` / `codex/stabilization-20260809`. В неё выборочно скопированы 365 проверенных файлов после усиления `.gitignore`. `.gitattributes` сохраняет `stabilization/rescue/**` byte-exact при `core.autocrlf=true`. Финальный staged gate прошёл, baseline зафиксирован локальным commit; push не выполнялся.
