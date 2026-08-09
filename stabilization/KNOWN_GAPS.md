# Известные пробелы и дефекты стабилизации

Updated: 2026-08-09

## Блокирующие

1. `profile_aware_preflight_engine_candidate_v0_1.py` из rescue старого worktree не проходит Python AST: после строки `memory_pass = True` остались две лишние строки 429–430 от отменённого memory-threshold выражения. Evidence snapshot не изменяется; исправление нужно сделать в новой ветке и покрыть тестом.
2. Generator live-конфиги используют абсолютные пути и старые Batch 58/60 источники. Они исключены из rescue и не могут быть перенесены как каноническая конфигурация.
3. Product Readiness и Release остаются заблокированы; per-SKU `10 shared + 1 exact-size slide 06` assembler ещё не доказан.

## Важные, но не потеря данных

- `verify_full_face_source_wrap.py` восстановлен из backup и подтверждён заголовком активного `.pyc`, но ещё не выполнен как тест и не включён в active source snapshot.
- `requirements.txt` не закрепляет версии библиотек; lock-файл можно создавать только после проверки рабочего окружения.
- GitHub connector сейчас не видит приватный repository; последний remote-state известен только по локальным cached refs.
- `.gitignore` канонического repository не закрывает `.env`, private-key patterns, live generator config и `outputs/`; предложенные правила лежат в `PROPOSED_GITIGNORE_ADDITIONS_v1.txt`.
- Source Vault не построен: в текущем каталоге есть builder script, но нет подтверждённого готового vault.

## Правило обработки

Ни один из этих пробелов не разрешает подменять текущие authority, придумывать данные, снимать Release block или изменять evidence snapshots.
