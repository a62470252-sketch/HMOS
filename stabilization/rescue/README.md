# Аварийный снимок HeroGenerator

Цель — сохранить единственную обнаруженную рабочую реализацию генератора до реорганизации проекта.

## Включено

- Python-исходники и проверочные инструменты;
- Windows launchers и build-конфигурация;
- `VERSION.*`, requirements и документация;
- статические `template`, `format_templates`, `format_templates_clean` и `layered_templates`.

Шаблоны имеют статус `candidate/runtime templates`. Они не становятся Approved автоматически: их происхождение и визуальное соответствие утверждённым HMOS-эталонам ещё должны пройти отдельную проверку.

## Исключено

- `.runtime_deps`, `__pycache__` и `*.pyc`;
- `input`, исходные картины и закрытые данные;
- `config.json`, `project.json`, `product_data.json` и другие live-конфиги;
- approvals, snapshots, debug и smoke-результаты;
- preview/release outputs, кэши и логи.

Поэтому снимок намеренно не запускается «как есть». Для восстановления потребуется безопасный локальный config overlay, который не попадает в Git, затем синтетический smoke-тест и только после него тест на одной картине.

`SOURCE_SNAPSHOT_MANIFEST.json` содержит SHA-256 каждого скопированного файла. Сам manifest не входит в собственный хэш-набор.

## Rescue worktree архивированного чата

`wt-pipeline-20260809/` сохраняет рабочие версии 9 modified и 75 untracked файлов старой ветки профильного pipeline. Внутри:

- `WORKTREE_STATE_MANIFEST.json` — исходные repo-relative пути, Git-статус, base blob для modified-файлов и SHA-256;
- `files/component/` — содержимое прежнего `development/engineering/holstory-production-pipeline/`;
- `files/repository-root/` — файлы, находившиеся у корня старого worktree.

Общий префикс пути сокращён только в storage layout из-за ограничения Windows. Оригинальный путь каждого файла полностью сохранён в manifest.

Три старых файла в `files/repository-root/pipeline/` не совпадают с текущими authority в корневом `pipeline/`. Они являются evidence старого состояния и не должны копироваться поверх текущих файлов.

## Восстановленный исходник проверки wrap

`recovered-source/verify_full_face_source_wrap.py` найден в резервной копии генератора. Его размер и timestamp точно совпадают с данными заголовка единственного `.pyc`, оставшегося в активном кандидате; Python AST parse проходит. Файл сохранён с manifest, но имеет статус `RECOVERED_CANDIDATE_NOT_ACTIVE` до отдельного теста и code review.
