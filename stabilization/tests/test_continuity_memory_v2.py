from __future__ import annotations

import ast
from contextlib import redirect_stderr
import hashlib
import io
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STABILIZATION_ROOT = PROJECT_ROOT / "stabilization"
sys.path.insert(0, str(STABILIZATION_ROOT))

import verify_continuity_memory_v2 as memory  # noqa: E402


class ContinuityMemoryV2Tests(unittest.TestCase):
    def _fixture(self, parent: Path) -> Path:
        target = parent / "view"
        target.mkdir()
        for relative in memory.ROOT_DOCUMENTS:
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT_ROOT / relative, destination)
        shutil.copytree(
            PROJECT_ROOT / "decisions",
            target / "decisions",
            dirs_exist_ok=True,
        )
        stabilization = target / "stabilization"
        stabilization.mkdir()
        for source in (PROJECT_ROOT / "stabilization").glob("*.md"):
            shutil.copy2(source, stabilization / source.name)
        return target

    @staticmethod
    def _snapshot(root: Path) -> dict[str, str]:
        selected = [root / relative for relative in memory.ROOT_DOCUMENTS]
        selected.extend(sorted((root / "decisions").glob("*.md")))
        selected.extend(sorted((root / "stabilization").glob("*.md")))
        selected.append(root / "stabilization" / "verify_continuity_memory_v2.py")
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in selected
        }

    @staticmethod
    def _decision(root: Path, name: str) -> Path:
        return root / "decisions" / name

    @staticmethod
    def _write_text(path: Path, text: str) -> None:
        path.write_bytes(text.encode("utf-8"))

    def test_current_memory_passes_without_writing(self) -> None:
        before = self._snapshot(PROJECT_ROOT)
        result = memory.validate_continuity_memory(PROJECT_ROOT)
        after = self._snapshot(PROJECT_ROOT)
        expected_decisions = len(
            [
                path
                for path in (PROJECT_ROOT / "decisions").glob("*.md")
                if path.name != "README.md"
            ]
        )
        report_names = [
            path.name
            for path in (PROJECT_ROOT / "stabilization").glob("PHASE_*.md")
        ]
        self.assertEqual(before, after)
        self.assertGreaterEqual(expected_decisions, 109)
        self.assertEqual(result["version"], "2.9")
        self.assertEqual(result["status"], "PASS_NO_WRITE")
        self.assertEqual(result["decision_count"], expected_decisions)
        self.assertEqual(result["stabilization_report_count"], len(report_names))
        self.assertEqual(
            result["latest_phase"],
            max(memory._report_endpoint(name) for name in report_names),
        )
        self.assertFalse(result["mutation_allowed"])
        self.assertFalse(result["release_allowed"])
        self.assertTrue(result["knowledge_entrypoint_current"])
        self.assertTrue(result["start_commercial_rules_current"])
        self.assertTrue(result["source_receipt_creation_status_current"])
        self.assertTrue(result["commercial_passport_rule_chain_consistent"])
        self.assertTrue(result["catalog_grouping_rule_chain_consistent"])
        self.assertTrue(result["catalog_validator_contract_current"])

    @staticmethod
    def _receipt_documents() -> dict[str, str]:
        return {
            relative: (PROJECT_ROOT / relative).read_text(encoding="utf-8")
            for relative in ("START_HERE.md", "CURRENT_STATE.md", "DATA_SOURCES.md")
        }

    def test_receipt_status_cannot_be_removed_or_changed(self) -> None:
        original = self._receipt_documents()
        mutations = (
            ("Создание новой квитанции источников заблокировано", "Создание разрешено"),
            ("CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED", "MIGRATION_NOT_REQUIRED"),
            ("Историческая квитанция сохранена без изменений и остаётся валидной.", ""),
        )
        for relative in original:
            for current, altered in mutations:
                with self.subTest(relative=relative, current=current):
                    documents = dict(original)
                    self.assertIn(current, documents[relative])
                    documents[relative] = documents[relative].replace(current, altered, 1)
                    with self.assertRaises(memory.ContinuityError) as caught:
                        memory._validate_source_receipt_status(documents)
                    self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_stale_receipt_claim_fails_even_beside_current_status(self) -> None:
        original = self._receipt_documents()
        claims = (
            "Действующий fail-closed scanner теперь создаёт доверенный receipt.",
            "ДЕЙСТВУЮЩИЙ fail-closed scanner теперь\nсоздаёт доверенный `receipt`.",
        )
        for relative in original:
            for claim in claims:
                with self.subTest(relative=relative, claim=claim):
                    documents = dict(original)
                    documents[relative] = documents[relative].replace(
                        "Создание новой квитанции", claim + "\nСоздание новой квитанции", 1
                    )
                    with self.assertRaises(memory.ContinuityError) as caught:
                        memory._validate_source_receipt_status(documents)
                    self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_receipt_status_in_history_cannot_replace_active_section(self) -> None:
        original = self._receipt_documents()
        headings = {
            "START_HERE.md": "Текущая архитектура паспортов по размерам",
            "CURRENT_STATE.md": "Immediate owner-visible status",
            "DATA_SOURCES.md": "Правило размерных коммерческих паспортов",
        }
        for relative, heading in headings.items():
            with self.subTest(relative=relative):
                documents = dict(original)
                marker = "## " + heading
                self.assertIn(marker, documents[relative])
                documents[relative] = documents[relative].replace(
                    marker, "## Исторические сведения", 1
                ) + "\n" + marker + "\n\nСтатус не указан.\n"
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory._validate_source_receipt_status(documents)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_receipt_status_allows_markdown_reflow(self) -> None:
        documents = {
            relative: text.replace("`", "").replace(
                "до отдельной миграции", "до\n  отдельной   миграции"
            )
            for relative, text in self._receipt_documents().items()
        }
        memory._validate_source_receipt_status(documents)

    def test_start_commercial_clauses_cannot_be_removed_or_changed(self) -> None:
        mutations = (
            ("поле\n`Тип картины` должно содержать ровно три различных значения.",
             "поле\n`Тип картины` может содержать одно значение."),
            ("точную тройку: `интерьерная`,", "точную тройку: `интерьерная картина`,"),
            ("`настенная`, `декоративная`. Она заменяет", "`настенная`, `панно`. Она заменяет"),
            ("ожидание двух значений только для КИ1487(28х35)", "значения всех товаров"),
            ("КИ1486 размером 35×44", "КИ1487 размером 28×35"),
            ("и не доказывают\nпроверку или сохранение", "и доказывают\nпроверку или сохранение"),
            ("техническая проверка актуального поля и значений точной карточки КИ1487",
             "автоматическая загрузка без проверки"),
            ("ровно по `3`", "не более `3`"),
            ("`с креплением` обязательно", "`с креплением` необязательно"),
            ("фильтр HOLSTORY", "необязательный признак"),
            ("Ещё два значения", "Ещё одно значение"),
            ("утверждённого расширенного", "ещё не утверждённого"),
            ("по факту конкретного товара", "для отличия от другого размера"),
            ("`Высокая детализация изображения`", "`Неутверждённая детализация`"),
            ("Смысловые дубли нельзя", "Смысловые дубли можно"),
            ("`на деревянном подрамнике`", "`ложное свойство`"),
            ("Полный словарь закреплён в", "Неподтверждённый черновик хранится в"),
            ("Если трёх подтверждённых правдивых значений нет", "В любом случае"),
            ("не имеет жёсткого верхнего ограничения", "имеет жёсткий верхний предел"),
            ("обычный ориентир — `30–60`", "обязательный предел — `30–60`"),
            ("`30–60`", "`20–30`"),
            ("`20–30`", "`10–20`"),
            ("`10–20`", "`20–30`"),
            ("без числовой нормы", "с обязательной числовой нормой"),
            ("Количество нельзя добивать", "Количество можно добивать"),
            ("целиком загружать в WB как список ключей", "использовать для проверки"),
            ("даже после машинного PASS", "только до машинного PASS"),
        )
        for current, altered in mutations:
            with self.subTest(current=current), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                start = root / "START_HERE.md"
                original = start.read_text(encoding="utf-8")
                self.assertIn(current, original)
                self._write_text(start, original.replace(current, altered, 1))
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_restoring_either_stale_start_paragraph_fails_closed(self) -> None:
        mutations = (
            (
                "По прямому решению владельца поля",
                "Восстановленный пакет WB/MPSTATS/MarketGuru",
                "По прямому решению владельца поля `Назначение подарка`, `Повод` и\n"
                "`Особенности картины` должны содержать ровно по `3` правдивых значения. Сейчас\n"
                "для поля WB `Особенности картины` подтверждено только точное значение\n"
                "`с креплением`. Факты `галерейная натяжка` и `на деревянном подрамнике` нельзя\n"
                "молча считать значениями этого поля. До подтверждения WB ещё двух точных\n"
                "значений финальный коммерческий паспорт остаётся заблокированным.\n\n",
            ),
            (
                "Полный доказательный SEO-пул картины",
                "Версия валидатора размерного пакета",
                "Точное количество SEO-запросов пока не утверждено. Релевантность, уровни\n"
                "`A–D`, естественность описания и каталоговая совместимость соседей требуют\n"
                "отдельной содержательной проверки даже после машинного PASS.\n\n",
            ),
        )
        for first, last, stale in mutations:
            with self.subTest(first=first), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                start = root / "START_HERE.md"
                original = start.read_text(encoding="utf-8")
                self.assertIn(first, original)
                self.assertIn(last, original)
                begin = original.index(first)
                end = original.index(last, begin)
                self._write_text(start, original[:begin] + stale + original[end:])
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_stale_start_claims_fail_even_when_current_rules_remain(self) -> None:
        claims = (
            "Для поля WB `Особенности картины` подтверждено только точное значение `с креплением`.",
            "Факты `галерейная натяжка` и `на деревянном подрамнике` нельзя молча считать значениями этого поля.",
            "До подтверждения WB ещё двух точных значений финальный коммерческий паспорт остаётся заблокированным.",
            "Точное количество SEO-запросов пока не утверждено.",
        )
        for claim in claims:
            for position in ("before", "after"):
                for formatting in ("original", "reflowed"):
                    with self.subTest(claim=claim, position=position, formatting=formatting):
                        with tempfile.TemporaryDirectory() as raw:
                            root = self._fixture(Path(raw))
                            start = root / "START_HERE.md"
                            original = start.read_text(encoding="utf-8")
                            anchor = (
                                "По прямому решению владельца поля"
                                if position == "before"
                                else "Версия валидатора размерного пакета"
                            )
                            self.assertIn(anchor, original)
                            injected = claim
                            if formatting == "reflowed":
                                injected = "\n".join(claim.replace("`", "").upper().split())
                            self._write_text(
                                start, original.replace(anchor, injected + "\n\n" + anchor, 1)
                            )
                            with self.assertRaises(memory.ContinuityError) as caught:
                                memory.validate_continuity_memory(root)
                            self.assertEqual(
                                caught.exception.code, memory.STATE_CONSISTENCY_INVALID
                            )

    def test_start_current_section_is_unique_and_not_satisfied_by_history(self) -> None:
        heading = "## Текущая архитектура паспортов по размерам"
        for mutation in ("missing", "duplicate", "history_only"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                start = root / "START_HERE.md"
                original = start.read_text(encoding="utf-8")
                self.assertEqual(original.count(heading), 1)
                if mutation == "missing":
                    altered = original.replace(heading, "## Историческая архитектура", 1)
                elif mutation == "duplicate":
                    altered = original + "\n" + heading + "\n"
                else:
                    first = original.index("По прямому решению владельца поля")
                    last = original.index("Версия валидатора размерного пакета", first)
                    altered = (
                        original[:first] + original[last:]
                        + "\n## Историческая справка\n\n" + original[first:last]
                    )
                self._write_text(start, altered)
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_equivalent_atx_headings_cannot_hide_duplicate_start_sections(self) -> None:
        original = (PROJECT_ROOT / "START_HERE.md").read_text(encoding="utf-8")
        heading = "## Текущая архитектура паспортов по размерам"
        self.assertEqual(original.count(heading), 1)
        variants = (
            heading + " ##",
            " " + heading,
            "   " + heading + " ###",
            heading.replace("## ", "##  ", 1),
            heading.replace("## ", "##\t", 1),
            heading.upper(),
        )
        for variant in variants:
            with self.subTest(heading=variant):
                # Единственный эквивалентно оформленный раздел остаётся допустимым.
                memory._validate_start_commercial_rules(original.replace(heading, variant, 1))
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory._validate_start_commercial_rules(
                        original + "\n" + variant
                        + "\n\nТочное количество SEO-запросов пока не утверждено.\n"
                    )
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_start_formatting_and_separate_historical_evidence_are_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            start = root / "START_HERE.md"
            original = start.read_text(encoding="utf-8")
            first = original.index("По прямому решению владельца поля")
            last = original.index("Версия валидатора размерного пакета", first)
            reflowed = "\n".join(original[first:last].replace("`", "").split())
            self._write_text(start, original[:first] + reflowed + "\n\n" + original[last:])
            changelog = root / "CHANGELOG.md"
            self._write_text(
                changelog,
                changelog.read_text(encoding="utf-8")
                + "\nИсторическая ошибка, больше не действует: "
                + "Точное количество SEO-запросов пока не утверждено.\n",
            )
            self.assertEqual(
                memory.validate_continuity_memory(root)["status"], "PASS_NO_WRITE"
            )

    def test_stale_knowledge_entrypoint_fails_closed(self) -> None:
        mutations = (
            (
                "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.17.md",
                "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md",
            ),
            (
                "HOLSTORY_KNOWLEDGE_INDEX_v1.11.md",
                "HOLSTORY_KNOWLEDGE_INDEX_v1.10.md",
            ),
            (
                "HOLSTORY_Production_Rules_v1.11.md",
                "HOLSTORY_Production_Rules_v1.10.md",
            ),
            (
                "HOLSTORY_Card_QA_Checklist_v1.7.md",
                "HOLSTORY_Card_QA_Checklist_v1.6.md",
            ),
            (
                "HOLSTORY_SEO_Standard_v1.5.md",
                "HOLSTORY_SEO_Standard_v1.4.md",
            ),
        )
        for current, stale in mutations:
            with self.subTest(current=current), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                readme = (
                    root
                    / "HOLSTORY_AI_KNOWLEDGE"
                    / "README_HOLSTORY_PROJECT_KNOWLEDGE.md"
                )
                self._write_text(
                    readme,
                    readme.read_text(encoding="utf-8").replace(current, stale, 1),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(
                    caught.exception.code,
                    memory.STATE_CONSISTENCY_INVALID,
                )

    def test_grouping_critical_rules_are_required_across_active_chain(self) -> None:
        relative = (
            "HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/"
            "HOLSTORY_Production_Rules_v1.11.md"
        )
        mutations = (
            (
                "Квадратные, вертикальные и горизонтальные пулы не смешиваются",
                "Ориентации можно смешивать",
            ),
            (
                "Порядок чисел физического размера не определяет `vertical`/`horizontal`",
                "Порядок чисел физического размера определяет ориентацию",
            ),
            (
                "Каждый eligible SKU входит ровно в одну WB Marketplace Group",
                "Eligible SKU может входить в несколько групп",
            ),
            (
                "полном попарном покрытии",
                "достаточно транзитивной цепочки",
            ),
            ("Жёсткий максимум — `30`", "Жёсткий максимум — `31`"),
            (
                "Искусственные хвосты по `1–2`",
                "Хвосты разрешены без причины",
            ),
            (
                "Catalog validator не доказывает происхождение receipt",
                "Catalog validator доказывает происхождение receipt",
            ),
        )
        for current, altered in mutations:
            with self.subTest(current=current), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                document = root / relative
                source_text = document.read_text(encoding="utf-8")
                self.assertIn(current, source_text)
                self._write_text(
                    document,
                    source_text.replace(current, altered, 1),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_catalog_validator_honest_boundary_is_required(self) -> None:
        relative = "pipeline/validate_catalog_grouping_v1.py"
        mutations = (
            (
                'STATUS = "PASS_FORMAL_CATALOG_GROUPING_CONSISTENCY"',
                'STATUS = "PASS_CATALOG_GROUPING"',
            ),
            (
                '"source_receipt_provenance_verified": False',
                '"source_receipt_provenance_verified": True',
            ),
            (
                '"source_receipt_provenance_generation_still_required": True',
                '"source_receipt_provenance_generation_still_required": False',
            ),
            (
                '"real_catalog_pass_achieved": False',
                '"real_catalog_pass_achieved": True',
            ),
            (
                "def _validate_orientation_for_size",
                "def _orientation_from_dimension_order",
            ),
        )
        for current, altered in mutations:
            with self.subTest(current=current), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                source = root / relative
                source_text = source.read_text(encoding="utf-8")
                self.assertIn(current, source_text)
                self._write_text(source, source_text.replace(current, altered, 1))
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_orientation_rule_is_required_in_primary_decision(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = self._decision(
                root,
                "2026-08-30-size-specific-passports-seo-groups-neighbors.md",
            )
            source_text = decision.read_text(encoding="utf-8")
            current = "квадратные, вертикальные и горизонтальные пулы не смешиваются"
            self.assertIn(current, source_text)
            self._write_text(
                decision,
                source_text.replace(
                    current,
                    "ориентационные пулы можно смешивать",
                    1,
                ),
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_active_validator_versions_are_read_from_code(self) -> None:
        mutations = (
            (
                "pipeline/validate_size_specific_commercial_passports_v1.py",
                'VERSION = "1.8"',
                'VERSION = "1.4"',
            ),
            (
                "pipeline/validate_catalog_grouping_v1.py",
                'VERSION = "1.0"',
                'VERSION = "0.9"',
            ),
        )
        for relative, current, stale in mutations:
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                source = root / relative
                source_text = source.read_text(encoding="utf-8")
                self.assertIn(current, source_text)
                self._write_text(
                    source,
                    source_text.replace(current, stale, 1),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_commercial_feature_and_seo_rules_are_required(self) -> None:
        mutations = (
            ("ровно по `3`", "не более `3`"),
            (
                "`с креплением`",
                "`неподтверждённое обязательное значение`",
            ),
            (
                "`Высокая детализация изображения`",
                "`неподтверждённая детализация`",
            ),
            (
                "Смысловые дубли нельзя ставить вместе",
                "Смысловые дубли разрешено ставить вместе",
            ),
            (
                "эти ветки остаются fail-closed",
                "эти ветки считаются поддержанными",
            ),
            (
                "не имеет жёсткого",
                "имеет жёсткое",
            ),
            ("`30–60`", "`5–10`"),
            ("`20–30`", "`5–10`"),
            ("`10–20`", "`1–2`"),
            ("Текущая версия `1.4`", "Текущая версия `1.3`"),
        )
        for current, altered in mutations:
            with self.subTest(current=current), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                decision = self._decision(
                    root,
                    "2026-08-30-size-specific-passports-seo-groups-neighbors.md",
                )
                self._write_text(
                    decision,
                    decision.read_text(encoding="utf-8").replace(
                        current,
                        altered,
                    ),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(
                    caught.exception.code,
                    memory.STATE_CONSISTENCY_INVALID,
                )

    def test_status_vocabulary_is_exact_and_all_six_are_present(self) -> None:
        self.assertEqual(
            memory.ALLOWED_DECISION_STATUSES,
            {
                "ACCEPTED",
                "ACCEPTED_CONTRACT",
                "USER_CONFIRMED",
                "USER_CONFIRMED_ACTIVE",
                "USER_CONFIRMED_COMPLETED",
                "ACCEPTED_EXECUTION_RESULT",
            },
        )
        statuses = {
            memory._decision_status(path.read_text(encoding="utf-8"))
            for path in (PROJECT_ROOT / "decisions").glob("*.md")
            if path.name != "README.md"
        }
        self.assertEqual(statuses, memory.ALLOWED_DECISION_STATUSES)

    def test_english_russian_quoted_plain_and_allowed_suffixes_pass(self) -> None:
        variants = (
            "Status: ACCEPTED",
            "Статус: ACCEPTED",
            "Status: `ACCEPTED` under delegated stabilization autonomy",
            "Статус: `ACCEPTED`<br>",
            "Status: `ACCEPTED` under\n"
            "`2026-08-09-delegated-stabilization-autonomy.md`<br>",
        )
        for variant in variants:
            with self.subTest(variant=variant), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                decision = self._decision(root, "2026-08-09-product-data-authority.md")
                self._write_text(
                    decision,
                    decision.read_text(encoding="utf-8").replace(
                        "Status: `ACCEPTED`<br>", variant, 1
                    ),
                )
                self.assertEqual(
                    memory.validate_continuity_memory(root)["status"], "PASS_NO_WRITE"
                )

    def test_dangling_or_altered_multiline_status_suffix_fails_closed(self) -> None:
        variants = (
            "Status: `ACCEPTED` under",
            "Status: `ACCEPTED` under\nARBITRARY_CONTINUATION",
            "Status: `ACCEPTED` under\n"
            "`2026-08-09-other-authority.md`<br>",
            "Status: `ACCEPTED` under\n"
            "`2026-08-09-delegated-stabilization-autonomy.md`<br>ALTERED",
        )
        for variant in variants:
            with self.subTest(variant=variant), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                decision = self._decision(root, "2026-08-09-product-data-authority.md")
                self._write_text(
                    decision,
                    decision.read_text(encoding="utf-8").replace(
                        "Status: `ACCEPTED`<br>", variant, 1
                    ),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

    def test_draft_and_unknown_statuses_fail_closed(self) -> None:
        for status in ("DRAFT", "SOMETHING_UNKNOWN"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                decision = self._decision(root, "2026-08-09-product-data-authority.md")
                self._write_text(
                    decision,
                    decision.read_text(encoding="utf-8").replace(
                        "Status: `ACCEPTED`<br>", f"Status: `{status}`<br>", 1
                    ),
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

    def test_missing_duplicate_and_unindexed_decisions_fail_closed(self) -> None:
        mutations = ("missing", "duplicate", "unindexed")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                index = root / "decisions" / "README.md"
                entry = "- `2026-08-09-product-data-authority.md`\n"
                if mutation == "missing":
                    self._write_text(
                        index,
                        index.read_text(encoding="utf-8").replace(entry, "", 1),
                    )
                elif mutation == "duplicate":
                    self._write_text(
                        index,
                        index.read_text(encoding="utf-8") + entry,
                    )
                else:
                    self._write_text(
                        self._decision(root, "2026-08-29-synthetic-unindexed.md"),
                        "# Synthetic\n\nDate: 2026-08-29\nStatus: ACCEPTED\n",
                    )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

    def test_h1_date_and_status_are_required_but_h2_is_not(self) -> None:
        source_name = "2026-08-09-product-data-authority.md"
        mutations = ("h1", "date", "status")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                decision = self._decision(root, source_name)
                text = decision.read_text(encoding="utf-8")
                if mutation == "h1":
                    text = text.replace("# Decision: product-data authority and exact identity\n", "", 1)
                elif mutation == "date":
                    text = text.replace("Decision date: 2026-08-09\n", "", 1)
                else:
                    text = text.replace("Status: `ACCEPTED`<br>\n", "", 1)
                self._write_text(decision, text)
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = self._decision(root, source_name)
            text = decision.read_text(encoding="utf-8")
            self._write_text(
                decision,
                "\n".join(line for line in text.splitlines() if not line.startswith("## ")) + "\n",
            )
            self.assertEqual(
                memory.validate_continuity_memory(root)["status"], "PASS_NO_WRITE"
            )

    def test_missing_required_document_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            (root / "START_HERE.md").unlink()
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
        self.assertEqual(caught.exception.code, memory.DOCUMENT_INVALID)

    def test_invalid_utf8_nul_trailing_space_and_missing_newline_fail(self) -> None:
        mutations = (b"\xff\xfe", b"# safe\x00value\n", b"# safe  \n", b"# safe")
        for content in mutations:
            with self.subTest(length=len(content)), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                (root / "CURRENT_STATE.md").write_bytes(content)
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DOCUMENT_INVALID)

    def test_report_index_and_latest_phase_fail_closed(self) -> None:
        for mutation in ("unindexed", "missing_reference", "stale_status"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                readme = root / "stabilization" / "README.md"
                if mutation == "unindexed":
                    (root / "stabilization" / "PHASE_99_SYNTHETIC_2026-08-29.md").write_text(
                        "# Phase 99 — synthetic\n", encoding="utf-8"
                    )
                    expected = memory.REPORT_INDEX_INVALID
                elif mutation == "missing_reference":
                    self._write_text(
                        readme,
                        readme.read_text(encoding="utf-8").replace(
                            "- `PHASE_1_BASELINE_2026-08-09.md` —", "- omitted —", 1
                        ),
                    )
                    expected = memory.REPORT_INDEX_INVALID
                else:
                    text = readme.read_text(encoding="utf-8")
                    status = re.search(
                        r"PHASE_(\d+)_[A-Z0-9_]+\s*/\s*RELEASE_BLOCKED", text
                    )
                    self.assertIsNotNone(status)
                    assert status is not None
                    stale = str(int(status.group(1)) - 1)
                    self._write_text(
                        readme,
                        text[: status.start(1)] + stale + text[status.end(1) :],
                    )
                    expected = memory.STATE_CONSISTENCY_INVALID
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, expected)

    def test_reading_order_and_authority_facts_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            start = root / "START_HERE.md"
            text = start.read_text(encoding="utf-8")
            self._write_text(
                start,
                text.replace("`AGENTS.md`", "`TEMP.md`", 1)
                .replace("`DATA_SOURCES.md`", "`AGENTS.md`", 1)
                .replace("`TEMP.md`", "`DATA_SOURCES.md`", 1),
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = self._decision(root, "2026-08-09-media-master-and-sku-package.md")
            self._write_text(
                decision,
                decision.read_text(encoding="utf-8").replace(
                    "15 × 16 = 240 Media Master assets",
                    "15 × 16 = 241 Media Master assets",
                    1,
                ),
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            current = root / "CURRENT_STATE.md"
            self._write_text(
                current,
                current.read_text(encoding="utf-8").replace(
                    "`14/90` exact WB matches", "`15/90` exact WB matches", 1
                ),
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_machine_path_and_secret_are_blocked_without_echo(self) -> None:
        markers = (
            "Z:" + "\\" + "Users" + "\\" + "SYNTHETIC" + "\\" + "private\n",
            "AK" + "IA" + "A" * 16 + "\n",
        )
        for marker in markers:
            with self.subTest(kind=len(marker)), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                path = root / "CHANGELOG.md"
                self._write_text(
                    path,
                    path.read_text(encoding="utf-8") + marker,
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.SECURITY_POLICY_INVALID)
                self.assertNotIn(marker.strip(), str(caught.exception))

    def test_cli_errors_are_value_free_and_traceback_free(self) -> None:
        sentinel = "DO_NOT_ECHO_CONTINUITY_SENTINEL"
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = memory.main(["--unknown", sentinel])
        output = stderr.getvalue()
        self.assertEqual(code, 2)
        self.assertIn(memory.ARGUMENTS_INVALID, output)
        self.assertNotIn(sentinel, output)
        self.assertNotIn("Traceback", output)

        stderr = io.StringIO()
        with mock.patch.object(memory, "_main", side_effect=RuntimeError(sentinel)):
            with redirect_stderr(stderr):
                code = memory.main([])
        output = stderr.getvalue()
        self.assertEqual(code, 3)
        self.assertIn(memory.UNEXPECTED_FAILURE, output)
        self.assertNotIn(sentinel, output)
        self.assertNotIn("RuntimeError", output)
        self.assertNotIn("Traceback", output)

    def test_phase_range_endpoint_uses_end_of_range(self) -> None:
        self.assertEqual(
            memory._report_endpoint("PHASE_6_8_NO_RENDER_PREFLIGHT_2026-08-10.md"),
            8,
        )

    def test_module_ast_has_no_write_network_git_renderer_or_release_surface(self) -> None:
        source_path = STABILIZATION_ROOT / "verify_continuity_memory_v2.py"
        tree = ast.parse(
            source_path.read_text(encoding="utf-8"), filename=source_path.as_posix()
        )
        forbidden_imports = {
            "cv2",
            "numpy",
            "PIL",
            "requests",
            "urllib",
            "http",
            "socket",
            "subprocess",
            "shutil",
            "git",
            "selenium",
            "playwright",
            "hero",
            "project_generator",
        }
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertFalse(imported & forbidden_imports)
        forbidden_calls = {
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "rmdir",
            "rename",
            "replace",
            "remove",
            "rmtree",
            "copy",
            "copy2",
            "move",
            "run",
            "Popen",
            "system",
        }
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertFalse(called & forbidden_calls)
        function_names = {
            node.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertFalse(
            function_names
            & {"write", "repair", "copy", "commit", "push", "render", "release", "upload"}
        )

    def test_v1_implementation_remains_byte_exact(self) -> None:
        digest = hashlib.sha256(
            (STABILIZATION_ROOT / "verify_continuity_memory_v1.py").read_bytes()
        ).hexdigest()
        self.assertEqual(
            digest,
            "8f36eb6059fc68464bf8d23e74a91ad62f1892e5a5be0518d80bb9ec5e7c6830",
        )


if __name__ == "__main__":
    unittest.main()
