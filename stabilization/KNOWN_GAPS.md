# Известные пробелы и дефекты стабилизации

Updated: 2026-08-09

## Блокирующие или удерживающие Release

1. `profile_aware_preflight_engine_candidate_v0_1.py` в immutable rescue старого
   worktree по-прежнему не проходит Python AST и не изменяется. Исправленная
   копия существует только в явно quarantined `legacy-15x11` и не является
   текущим pipeline.
2. Старые live-конфиги с абсолютным путём и Batch 58/60 остаются superseded
   evidence. Новые base-конфиги безопасны для validation, но их visual tuning
   и физическая геометрия ещё не имеют production approval.
3. Product Readiness и Release остаются заблокированы. Per-SKU планировщик уже
   доказывает состав `10 shared + 1 exact-size slide 06` на синтетических файлах,
   но копирование пакета и запись Release-манифеста технически заблокированы.
4. Phase 4 доставляет в генератор доверенный physical-format plan и числовые
   размеры, но не разблокирует Hero. Текущий renderer ещё не доказал точное
   выделение 1 см с каждой стороны — 2 см суммарно по ширине и высоте,
   35×44→33×42 — непрерывное распределение source content и отсутствие
   mirror/edge-repeat/extrapolated/flat/invented wrap.
5. Принятый 1 см source-wrap band и Approved физическая глубина изделия 1.7 см
   должны храниться как разные факты. Один общий `wrap_thickness` не может быть
   authority для обоих.

## Важные, но не потеря данных

- `verify_full_face_source_wrap.py` восстановлен из backup и подтверждён заголовком активного `.pyc`, но ещё не выполнен как тест и не включён в active source snapshot.
- `requirements.txt` не закрепляет версии библиотек; lock-файл можно создавать только после проверки рабочего окружения.
- GitHub connector сейчас не видит приватный repository; последний remote-state известен только по локальным cached refs.
- Стабилизационный worktree уже закрывает `.env`, private-key patterns, live
  generator config и `outputs/`. Старые рабочие корни нельзя очищать или bulk-stage,
  потому что их собственное состояние и история остаются небезопасными.
- Source Vault не построен: builder script находится только во внешнем смешанном
  evidence-workspace за пределами канонического worktree, не является authority,
  а подтверждённого готового vault нет.
- Реальный local binding locator, реальные profile workspaces и executable
  runner не создавались. Planned runner/override остаются BLOCKED stubs до
  отдельного reviewed unlock.
- Current source validation is pinned to the accepted matrix facts, but the
  workbook scanner still derives some validation fields from seller-article
  syntax and does not pin complete Upload/WB workbook hashes. Production unlock
  requires explicit Upload columns and reviewed source-file hashes; article
  text remains only the exact join identity.

## Правило обработки

Ни один из этих пробелов не разрешает подменять текущие authority, придумывать данные, снимать Release block или изменять evidence snapshots.
