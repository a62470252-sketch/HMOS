from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import ast
import importlib.util
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "pipeline" / "validate_size_specific_commercial_passports_v1.py"
SPEC = importlib.util.spec_from_file_location("size_specific_passports", SOURCE)
assert SPEC is not None and SPEC.loader is not None
subject = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(subject)


def _valid_records() -> list[dict[str, object]]:
    common_facts = {
        "Бренд": "Holstory",
        "Страна производства": "Россия",
        "Техника исполнения": "цифровая печать",
    }
    return [
        {
            "artwork_key": "СИНТЕТИЧЕСКИЙ-ТЕСТ-A",
            "seller_article": "СИНТЕТИЧЕСКИЙ-ТЕСТ-A(28х35)",
            "size": "28х35",
            "marketplace_name": "Синтетическое тестовое название A 28х35",
            "description": "Первое синтетическое описание для проверки правила.",
            "seo_queries": ["синтетический запрос a", "тест размера 28х35"],
            "adaptive_characteristics": {
                "Рисунок картины": "города и страны",
                "Назначение подарка": ["Коллеге для неё"],
            },
            "factual_characteristics": deepcopy(common_facts),
            "group_key": "28х35:город:01",
            "neighbor_seller_articles": [
                "СИНТЕТИЧЕСКИЙ-ТЕСТ-B(28х35)",
                "СИНТЕТИЧЕСКИЙ-ТЕСТ-C(28х35)",
            ],
            "source_refs": ["синтетическая тестовая запись"],
        },
        {
            "artwork_key": "СИНТЕТИЧЕСКИЙ-ТЕСТ-A",
            "seller_article": "СИНТЕТИЧЕСКИЙ-ТЕСТ-A(35×44)",
            "size": "35×44",
            "marketplace_name": "Синтетическое тестовое название B 35х44",
            "description": "Второе синтетическое описание для проверки правила.",
            "seo_queries": ["синтетический запрос b", "тест размера 35х44"],
            "adaptive_characteristics": {
                "Рисунок картины": "архитектура",
                "Назначение подарка": ["Другу"],
            },
            "factual_characteristics": deepcopy(common_facts),
            "group_key": "35х44:архитектура:07",
            "neighbor_seller_articles": [
                "СИНТЕТИЧЕСКИЙ-ТЕСТ-D(35х44)",
                "СИНТЕТИЧЕСКИЙ-ТЕСТ-E(35х44)",
            ],
            "source_refs": ["синтетическая тестовая запись"],
        },
    ]


class SizeSpecificCommercialPassportsTests(unittest.TestCase):
    def test_independent_size_profiles_pass_and_facts_may_repeat(self) -> None:
        result = subject.validate_size_specific_commercial_passports(
            _valid_records(), ["28×35", "35х44"]
        )
        self.assertEqual(
            result["status"], "PASS_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS"
        )
        self.assertEqual(result["size_profile_count"], 2)
        self.assertEqual(result["group_count"], 2)
        self.assertEqual(result["preferred_group_member_count"], 28)
        self.assertEqual(result["max_group_member_count"], 30)
        self.assertEqual(result["group_member_counts"], [3, 3])
        self.assertFalse(result["files_written"])

    def test_group_of_thirty_members_passes(self) -> None:
        records = _valid_records()
        records[0]["neighbor_seller_articles"] = [
            f"СИНТЕТИЧЕСКИЙ-СОСЕД-B{number:02d}(28х35)"
            for number in range(1, 30)
        ]
        result = subject.validate_size_specific_commercial_passports(
            records, ["28х35", "35х44"]
        )
        self.assertEqual(result["group_member_counts"], [30, 3])

    def test_group_over_thirty_members_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["neighbor_seller_articles"] = [
            f"СИНТЕТИЧЕСКИЙ-СОСЕД-B{number:02d}(28х35)"
            for number in range(1, 31)
        ]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_mechanically_copied_seo_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["seo_queries"] = deepcopy(records[0]["seo_queries"])
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_mechanically_copied_characteristics_are_rejected(self) -> None:
        records = _valid_records()
        records[1]["adaptive_characteristics"] = deepcopy(
            records[0]["adaptive_characteristics"]
        )
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_reordered_characteristic_values_are_still_a_copy(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"] = {
            "Синтетическое поле": ["Значение A", "Значение B"]
        }
        records[1]["adaptive_characteristics"] = {
            "синтетическое поле": ["значение b", "значение a"]
        }
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_case_only_name_and_description_changes_are_still_copies(self) -> None:
        records = _valid_records()
        records[1]["marketplace_name"] = str(
            records[0]["marketplace_name"]
        ).upper()
        records[1]["description"] = str(records[0]["description"]).upper()
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_normalized_duplicate_characteristic_value_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["adaptive_characteristics"] = {
            "Синтетическое поле": ["Значение", "значение"]
        }
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_normalized_duplicate_seo_query_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["seo_queries"] = [
            "Синтетический запрос",
            "синтетический запрос",
        ]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_same_group_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["group_key"] = records[0]["group_key"]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_same_neighbor_artworks_are_rejected_between_sizes(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = [
            "СИНТЕТИЧЕСКИЙ-ТЕСТ-B(35х44)",
            "СИНТЕТИЧЕСКИЙ-ТЕСТ-C(35х44)",
        ]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_neighbor_from_another_size_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = [
            "СИНТЕТИЧЕСКИЙ-ТЕСТ-D(28х35)"
        ]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_normalized_duplicate_neighbor_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = [
            "СИНТЕТИЧЕСКИЙ-ТЕСТ-D(35х44)",
            "синтетический-тест-d(35х44)",
        ]
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_integer_and_equivalent_float_do_not_create_difference(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"] = {"Синтетическое число": 1}
        records[1]["adaptive_characteristics"] = {"синтетическое число": 1.0}
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_number_and_text_in_adaptive_field_are_rejected(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"] = {"Синтетическое поле": 1}
        records[1]["adaptive_characteristics"] = {"Синтетическое поле": "1"}
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_string_and_singleton_list_are_the_same_characteristic(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"] = {
            "Синтетическое поле": "Одно"
        }
        records[1]["adaptive_characteristics"] = {
            "синтетическое поле": ["одно"]
        }
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_unicode_composition_does_not_create_name_difference(self) -> None:
        records = _valid_records()
        records[0]["marketplace_name"] = "Синтетическая Йога"
        records[1]["marketplace_name"] = "Синтетическая И\u0306ога"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_invisible_format_character_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["description"] = "Синтетическое\u200bописание"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_punctuation_only_change_does_not_create_difference(self) -> None:
        records = _valid_records()
        records[0]["description"] = "Синтетическое описание: один пример."
        records[1]["description"] = "Синтетическое описание — один пример!"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_punctuation_inserted_inside_word_does_not_create_difference(self) -> None:
        records = _valid_records()
        records[0]["description"] = "Синтетическое описание"
        records[1]["description"] = "Синтети-ческое опи.сание"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_negative_zero_does_not_create_numeric_difference(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"] = {"Синтетическое число": 0}
        records[1]["adaptive_characteristics"] = {"синтетическое число": -0.0}
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_mixed_latin_cyrillic_word_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["description"] = "Xолст — синтетическая проверка"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_whole_word_confusables_do_not_create_difference(self) -> None:
        records = _valid_records()
        records[0]["marketplace_name"] = "СЕО"
        records[1]["marketplace_name"] = "CEO"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_non_latin_non_cyrillic_letters_are_rejected(self) -> None:
        records = _valid_records()
        records[1]["marketplace_name"] = "ΝΝΝ"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_extended_cyrillic_homoglyphs_are_rejected(self) -> None:
        records = _valid_records()
        records[1]["description"] = "ӏӏӏ ԁԁԁ ԝԝԝ"
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            subject.validate_size_specific_commercial_passports(
                records, ["28х35", "35х44"]
            )

    def test_validator_has_no_write_render_or_external_action_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "open",
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "run",
            "Popen",
            "urlopen",
            "render",
            "decode",
            "imread",
        }
        self.assertFalse(forbidden & names)
        self.assertFalse(forbidden & attributes)


if __name__ == "__main__":
    unittest.main()
