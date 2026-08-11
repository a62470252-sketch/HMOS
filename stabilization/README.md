# Стабилизация HMOS / HOLSTORY

Статус: `PHASE_18_CONTINUITY_MEMORY_CANDIDATE / RELEASE_BLOCKED`<br>
Дата начала: 2026-08-09

Этот каталог фиксирует безопасную исходную точку проекта. Он не объявляет текущий хаотичный workspace каноническим репозиторием и не разрешает Release.

## Текущее состояние стабилизации

1. Выбран канонический Git-контур и отдельная локальная stabilization-ветка;
   старые рабочие корни остаются evidence и не очищаются массово.
2. Immutable rescue и его SHA-256 manifests сохранены byte-exact и защищены
   отдельными проверками.
3. Base-конфиги, binding-план, physical-format handoff и точный SKU-план `10+1`
   существуют только в fail-closed/no-write режиме; Release не разрешён.
4. Pure exact-cm geometry authority отделяет canvas, полный размер, видимый
   фронт, 1 см source band, 1.7 см product depth и visual-QA boundary. Она
   остаётся no-render и не разблокирует Hero.
5. Pure raster adapter детерминированно переводит exact-cm plan в девять
   half-open pixel regions без crop/stretch/padding и без renderer I/O.
6. Slide-geometry policy сохраняет принятый `10+1`, запрещает
   self-certification shared slides и оставляет текущий набор заблокированным
   до reviewed neutral pins, per-size source contract и visual QA.
7. Path-free source-geometry contract проверяет шесть size/SHA-256/pixel
   records, но намеренно не подтверждает locator, content, QA или Release.
8. Neutral-slide certificates bind the effective config to exact contained
   template and optional lighting-template hashes. Only the exact current
   vertical forms of slides `05` and `11` are pinned for physical-geometry
   independence; renderer execution remains blocked.
9. A separate local six-size source locator validates exact identity,
   containment, PNG bytes/hashes/dimensions and point-of-use stability, while
   content/provenance/QA/render/Release remain false.
10. Slide template and lighting-template hashes now reach a locked point-of-use
    byte boundary. The exact contained PNG is reread and reverified before the
    same bytes can reach a decoder; changed bytes and template variants block.
11. Logical slide `06` now has six independent exact-size geometry plans and six
    separate policy/cache identities. Expansion and validation happen before
    output creation; sequential/fast transport is frozen and Release stays
    blocked.
12. Exact current vertical assets `07` and `08` are byte-pinned as negative
    geometry-bearing evidence. They fail the shared neutral contract with a
    dedicated code; changed forms revert to unproven and no renderer is unlocked.
13. An exact `.gitignore` rule and separate standard-library no-write CLI now
    connect the six-size locator to bound product validation without importing
    or unlocking the render generator. No real locator was used.
14. A one-time local Phase 17 package preserves the exact 62-file pending
    Phase 5–16 canonical delta. Its standard-library gate passes read-only
    against the pinned clean branch/commit, but independent review and canonical
    integration remain pending.
15. A read-only Phase 18 validator now checks the existing memory chain,
    decision/report indexes, accepted current-scope facts, lifecycle/Release
    markers and active-document secret/path hygiene. It does not repair or
    replace project memory and remains pending independent review.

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
- `PHASE_5_EXACT_CM_GEOMETRY_AUTHORITY_2026-08-09.md` — точная сантиметровая
  геометрия и непересекающееся 3×3 source-разбиение без renderer unlock.
- `PHASE_6_8_NO_RENDER_PREFLIGHT_2026-08-10.md` — exact raster partition,
  `10+1` slide-policy guard, прямой execution lock и результаты isolated tests.
- `PHASE_9_PER_SIZE_SOURCE_GEOMETRY_CONTRACT_2026-08-10.md` — path-free
  six-size source compatibility without source approval or renderer unlock.
- `PHASE_10_TEMPLATE_ASSET_HASH_BOUNDARY_2026-08-10.md` — contained asset-byte
  identity boundary established before the narrow Phase 12 certificates.
- `PHASE_11_PER_SIZE_SOURCE_LOCATOR_2026-08-10.md` — ignored local exact-size
  source boundary with no real data and no renderer connection.
- `PHASE_12_VERTICAL_NEUTRAL_CERTIFICATIONS_2026-08-10.md` — exact vertical
  physical-geometry certificates for slides `05` and `11`, with no renderer
  unlock.
- `PHASE_13_SLIDE_ASSET_POINT_OF_USE_2026-08-10.md` — exact preflight-to-decoder
  byte identity for slide assets, still behind the execution lock.
- `PHASE_14_SIX_SIZE_SLIDE_06_GEOMETRY_2026-08-10.md` — six exact no-render
  physical/geometry handoffs for the six size-specific slide-`06` masters.
- `PHASE_15_VERTICAL_SHARED_ASSET_CONFLICTS_2026-08-10.md` — byte-pinned negative
  geometry findings for exact current vertical slides `07` and `08`.
- `PHASE_16_SOURCE_LOCATOR_PREFLIGHT_2026-08-10.md` — exact ignored filename and
  aggregate-only six-size local-source validation without renderer connection.
- `PHASE_17_SELECTIVE_INTEGRATION_GATE_2026-08-10.md` — pinned 62-file pending
  delta and no-write canonical/payload verification without mutation authority.
- `PHASE_18_CONTINUITY_MEMORY_2026-08-10.md` — no-write validation of the
  existing durable memory chain, indexes, state markers and safety rules.
- `PROPOSED_GITIGNORE_ADDITIONS_v1.txt` — правила для review перед импортом.
- `rescue/README.md` — правила аварийного снимка генератора.
- `rescue/herogenerator-9.2.9-source/` — изолированная копия исходников и candidate-шаблонов.
- `scripts/New-GeneratorSourceSnapshot.ps1` — воспроизводимая процедура создания снимка.

## Запрещено в этой фазе

- `git add .`, `pull`, `reset`, `clean` и принудительное объединение историй;
- публикация live-конфигов, ключей, токенов, исходных Excel/WB-выгрузок и пользовательских данных;
- удаление или массовое перемещение старых файлов;
- массовый рендер, WB upload и формирование Release-пакета.

Следующий этап не разблокирует renderer автоматически: требуется reviewed real
selected-SKU/per-size source set с content/provenance review, pinned neutral
certification для shared slides, projection на фактическую глубину и отдельная
visual-QA boundary.

Выбранный контур: `HMOS_REPOSITORY`; рабочая ветка: `HMOS_STABILIZATION` / `codex/stabilization-20260809`. В неё выборочно скопированы 365 проверенных файлов после усиления `.gitignore`. `.gitattributes` сохраняет `stabilization/rescue/**` byte-exact при `core.autocrlf=true`. Финальный staged gate прошёл, baseline зафиксирован локальным commit; push не выполнялся.
