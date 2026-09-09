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

TEST_FEATURE_VALUES = (
    "с креплением",
    "Галерейная натяжка",
    "Готова к размещению на стене",
    "Влагостойкая поверхность",
)


def _common_facts() -> dict[str, object]:
    return {
        "Бренд": "Holstory",
        "Категория продавца": "Картины",
        "Рисунок картины": "города и страны",
        "Количество картин": 1,
        "Материал основы картины": ["Дерево", "Синтетический холст"],
        "Материал холста": "Полиэстер",
        "Техника исполнения": "Цифровая печать",
        "Страна производства": "Россия",
        "Комплектация": ["Картина на подрамнике — 1 шт."],
    }


def _seo_queries(prefix: str, count: int = 20) -> list[str]:
    return [f"{prefix} поисковая фраза {number}" for number in range(1, count + 1)]


def _valid_records() -> list[dict[str, object]]:
    return [
        {
            "artwork_key": "КИ9000",
            "seller_article": "КИ9000(28х35)",
            "size": "28х35",
            "marketplace_name": "Картина городская улица на холсте 28х35 см",
            "description": "Небольшой городской сюжет для спокойного интерьера.",
            "seo_queries": _seo_queries("маленький городской сюжет"),
            "adaptive_characteristics": {
                "Наименование картины": [
                    "Картина с городом",
                    "Городской пейзаж",
                    "Городская улица",
                ],
                "Назначение подарка": ["Другу", "Коллеге для неё", "Папе"],
                "Повод": ["Новоселье", "День рождения", "Просто так"],
                "Особенности картины": [
                    "с креплением",
                    "Галерейная натяжка",
                    "Высокая детализация изображения",
                ],
            },
            "factual_characteristics": _common_facts(),
            "group_key": "КИ:28х35:город:01",
            "neighbor_seller_articles": [
                "КИ9001(28х35)",
                "КИ9002(28х35)",
            ],
            "source_refs": list(subject.REQUIRED_RULE_SOURCE_REFS),
        },
        {
            "artwork_key": "КИ9000",
            "seller_article": "КИ9000(35×44)",
            "size": "35×44",
            "marketplace_name": "Городской пейзаж на холсте для кабинета 35х44 см",
            "description": "Средний формат с архитектурным сюжетом для рабочей зоны.",
            "seo_queries": _seo_queries("средний архитектурный сюжет"),
            "adaptive_characteristics": {
                "Наименование картины": [
                    "Интерьерная картина с городом",
                    "Архитектурный пейзаж",
                    "Картина городская улица",
                ],
                "Назначение подарка": ["Маме", "Сестре", "Любимому"],
                "Повод": ["Юбилей", "Новый год", "Свадьба"],
                "Особенности картины": [
                    "с креплением",
                    "Готова к размещению на стене",
                    "Влагостойкая поверхность",
                ],
            },
            "factual_characteristics": _common_facts(),
            "group_key": "КИ:35х44:архитектура:07",
            "neighbor_seller_articles": [
                "КИ9003(35х44)",
                "КИ9004(35х44)",
            ],
            "source_refs": list(subject.REQUIRED_RULE_SOURCE_REFS),
        },
    ]


def _validate(
    records: object,
    sizes: object = ("28×35", "35х44"),
) -> dict[str, object]:
    return subject.validate_size_specific_commercial_passports(records, sizes)


def _records_for_artwork(artwork_key: str) -> list[dict[str, object]]:
    # Синтетические записи проверяют только формальные ограничения, а не
    # содержательную пригодность паспорта или действующий словарь WB.
    records = _valid_records()
    for record in records:
        record["artwork_key"] = artwork_key
        record["seller_article"] = f"{artwork_key}({record['size']})"
    return records


class SizeSpecificCommercialPassportsTests(unittest.TestCase):
    def assert_invalid(self, records: object) -> None:
        with self.assertRaises(subject.SizeSpecificCommercialPassportError):
            _validate(records)

    def test_independent_size_profiles_pass_and_facts_may_repeat(self) -> None:
        result = _validate(_valid_records())
        self.assertEqual(
            result["status"], "PASS_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS"
        )
        self.assertEqual(result["version"], "1.8")
        self.assertEqual(result["size_profile_count"], 2)
        self.assertEqual(result["group_count"], 2)
        self.assertEqual(result["preferred_group_member_count"], 28)
        self.assertEqual(result["max_group_member_count"], 30)
        self.assertEqual(result["group_member_counts"], [3, 3])
        self.assertTrue(result["group_catalog_validation_required"])
        self.assertFalse(result["group_catalog_validation_executed"])
        self.assertTrue(result["catalog_group_validator_required"])
        self.assertFalse(result["catalog_group_validator_executed"])
        self.assertTrue(result["orientation_pool_validation_required"])
        self.assertFalse(result["orientation_pool_validation_executed"])
        self.assertTrue(result["whole_catalog_membership_validation_required"])
        self.assertFalse(result["whole_catalog_membership_validation_executed"])
        self.assertTrue(result["manual_seo_semantic_review_required"])
        self.assertTrue(
            result["artwork_name_search_evidence_manual_review_required"]
        )
        self.assertEqual(
            result["required_exact_three_fields"],
            [
                "Наименование картины",
                "Назначение подарка",
                "Повод",
                "Особенности картины",
            ],
        )
        self.assertEqual(result["active_seo_query_min"], 20)
        self.assertEqual(result["active_seo_query_max"], 30)
        self.assertEqual(result["seo_query_counts"], [20, 20])
        self.assertEqual(result["recommended_artwork_seo_pool_range"], [30, 60])
        self.assertEqual(result["recommended_seo_reserve_range"], [10, 20])
        self.assertFalse(result["artwork_seo_pool_has_hard_maximum"])
        self.assertEqual(result["supported_seller_types"], ["КИ"])
        self.assertEqual(result["mandatory_feature_value"], "с креплением")
        self.assertIn(
            "Высокая детализация изображения",
            result["confirmed_feature_values"],
        )
        self.assertFalse(result["files_written"])

    def test_feature_dictionary_contains_owner_approved_values(self) -> None:
        self.assertEqual(
            subject.MANDATORY_FEATURE_VALUE,
            "с креплением",
        )
        self.assertTrue(
            {
                "Высокая детализация изображения",
                "на подрамнике",
                "на деревянном подрамнике",
            }.issubset(subject.CONFIRMED_FEATURE_VALUES)
        )

    def test_mandatory_feature_filter_is_required(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Особенности картины"] = [
            "Галерейная натяжка",
            "Высокая детализация изображения",
            "Влагостойкая поверхность",
        ]
        self.assert_invalid(records)

    def test_semantic_duplicate_feature_pairs_are_rejected(self) -> None:
        pairs = (
            ("Галерейная натяжка", "Изображение продолжается по бокам"),
            ("на подрамнике", "на деревянном подрамнике"),
        )
        for left, right in pairs:
            with self.subTest(left=left, right=right):
                records = _valid_records()
                records[0]["adaptive_characteristics"]["Особенности картины"] = [
                    "с креплением",
                    left,
                    right,
                ]
                self.assert_invalid(records)

    def test_unknown_feature_value_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Особенности картины"] = [
            "с креплением",
            "Галерейная натяжка",
            "неподтверждённая особенность",
        ]
        self.assert_invalid(records)

    def test_group_of_thirty_members_passes(self) -> None:
        records = _valid_records()
        records[0]["neighbor_seller_articles"] = [
            f"КИ{number}(28х35)" for number in range(9101, 9130)
        ]
        result = _validate(records)
        self.assertEqual(result["group_member_counts"], [30, 3])

    def test_group_over_thirty_members_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["neighbor_seller_articles"] = [
            f"КИ{number}(28х35)" for number in range(9101, 9131)
        ]
        self.assert_invalid(records)

    def test_empty_neighbor_set_is_structurally_allowed(self) -> None:
        records = _valid_records()
        records[0]["neighbor_seller_articles"] = []
        result = _validate(records)
        self.assertEqual(result["group_member_counts"], [1, 3])

    def test_mechanically_copied_seo_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["seo_queries"] = deepcopy(records[0]["seo_queries"])
        self.assert_invalid(records)

    def test_active_seo_query_count_accepts_twenty_and_thirty(self) -> None:
        for count in (20, 30):
            with self.subTest(count=count):
                records = _valid_records()
                records[0]["seo_queries"] = _seo_queries(
                    "проверяемый городской сюжет",
                    count,
                )
                result = _validate(records)
                self.assertEqual(result["seo_query_counts"], [count, 20])

    def test_active_seo_query_count_rejects_nineteen_and_thirty_one(self) -> None:
        for count in (19, 31):
            with self.subTest(count=count):
                records = _valid_records()
                records[0]["seo_queries"] = _seo_queries(
                    "проверяемый городской сюжет",
                    count,
                )
                self.assert_invalid(records)

    def test_mechanically_copied_characteristics_are_rejected(self) -> None:
        records = _valid_records()
        records[1]["adaptive_characteristics"] = deepcopy(
            records[0]["adaptive_characteristics"]
        )
        self.assert_invalid(records)

    def test_case_only_name_and_description_changes_are_still_copies(self) -> None:
        records = _valid_records()
        records[1]["marketplace_name"] = str(
            records[0]["marketplace_name"]
        ).upper()
        records[1]["description"] = str(records[0]["description"]).upper()
        self.assert_invalid(records)

    def test_normalized_duplicate_seo_query_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["seo_queries"] = _seo_queries("городской запрос")
        records[1]["seo_queries"][0] = "Городской запрос"
        records[1]["seo_queries"][1] = "городской запрос"
        self.assert_invalid(records)

    def test_same_group_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["group_key"] = records[0]["group_key"]
        self.assert_invalid(records)

    def test_same_neighbor_artworks_are_rejected_between_sizes(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = [
            "КИ9001(35х44)",
            "КИ9002(35х44)",
        ]
        self.assert_invalid(records)

    def test_neighbor_from_another_size_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = ["КИ9003(28х35)"]
        self.assert_invalid(records)

    def test_neighbor_from_another_seller_type_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = ["КИД9003(35х44)"]
        self.assert_invalid(records)

    def test_normalized_duplicate_neighbor_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["neighbor_seller_articles"] = [
            "КИ9003(35х44)",
            "ки9003(35х44)",
        ]
        self.assert_invalid(records)

    def test_each_owner_exact_three_field_rejects_two_and_four_values(self) -> None:
        candidates = {
            "Наименование картины": [
                "Картина с городом",
                "Городской пейзаж",
                "Городская улица",
                "Интерьерная картина с городом",
            ],
            "Назначение подарка": ["Другу", "Маме", "Папе", "Сестре"],
            "Повод": ["Новоселье", "День рождения", "Просто так", "Юбилей"],
            "Особенности картины": list(TEST_FEATURE_VALUES),
        }
        for field, four in candidates.items():
            for count in (2, 4):
                with self.subTest(field=field, count=count):
                    records = _valid_records()
                    records[0]["adaptive_characteristics"][field] = four[:count]
                    self.assert_invalid(records)

    def test_artwork_names_must_be_distinct_after_normalization(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Наименование картины"] = [
            "Картина с городом",
            "картина с городом",
            "Городская улица",
        ]
        self.assert_invalid(records)

    def test_prohibited_claim_in_artwork_name_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Наименование картины"] = [
            "Картина с городом",
            "Городской пейзаж",
            "Картина маслом с городом",
        ]
        self.assert_invalid(records)

    def test_unknown_recipient_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Назначение подарка"] = [
            "Другу",
            "Коллеге для неё",
            "На кухню",
        ]
        self.assert_invalid(records)

    def test_unknown_occasion_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["adaptive_characteristics"]["Повод"] = [
            "Новоселье",
            "День рождения",
            "Профессиональный праздник",
        ]
        self.assert_invalid(records)

    def test_legacy_field_name_prazdniki_is_rejected_in_any_case(self) -> None:
        for field in ("Праздники", "праздники", "ПРАЗДНИКИ"):
            with self.subTest(field=field):
                records = _valid_records()
                records[0]["adaptive_characteristics"][field] = [
                    "Новоселье",
                    "День рождения",
                    "Просто так",
                ]
                self.assert_invalid(records)

    def test_non_ki_product_branch_is_fail_closed(self) -> None:
        records = _valid_records()
        for record in records:
            record["artwork_key"] = str(record["artwork_key"]).replace(
                "КИ",
                "КИД",
                1,
            )
            record["seller_article"] = str(record["seller_article"]).replace(
                "КИ",
                "КИД",
                1,
            )
            record["neighbor_seller_articles"] = [
                article.replace("КИ", "КИД", 1)
                for article in record["neighbor_seller_articles"]
            ]
        self.assert_invalid(records)

    def test_name_over_sixty_characters_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["marketplace_name"] = "А" * 61
        self.assert_invalid(records)

    def test_brand_in_name_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["marketplace_name"] = "Картина Holstory с городом"
        self.assert_invalid(records)

    def test_invalid_or_multiple_picture_subject_is_rejected(self) -> None:
        for value in ("современная архитектура", ["пейзаж", "архитектура"]):
            with self.subTest(value=value):
                records = _valid_records()
                records[0]["factual_characteristics"]["Рисунок картины"] = value
                self.assert_invalid(records)

    def test_ki1487_28x35_picture_type_missing_is_rejected(self) -> None:
        self.assert_invalid(_records_for_artwork("КИ1487"))

    def test_ki1487_28x35_picture_type_requires_exactly_three_values(self) -> None:
        # Первые три значения подтверждены владельцем только для КИ1487(28х35).
        values = ["интерьерная", "настенная", "декоративная", "Тестовое значение"]
        for count in (0, 1, 2, 4):
            with self.subTest(count=count):
                records = _records_for_artwork("КИ1487")
                records[0]["factual_characteristics"]["Тип картины"] = values[:count]
                self.assert_invalid(records)
        for container in (list, tuple):
            with self.subTest(container=container):
                records = _records_for_artwork("КИ1487")
                records[0]["factual_characteristics"]["Тип картины"] = container(
                    values[:3]
                )
                result = _validate(records)
                self.assertEqual(result["status"], subject.STATUS)
                self.assertEqual(result["version"], "1.8")
                self.assertFalse(result["wb_action_executed"])

    def test_ki1487_28x35_single_string_picture_type_is_rejected(self) -> None:
        for value in ("интерьерная", "интерьерная картина"):
            with self.subTest(value=value):
                records = _records_for_artwork("КИ1487")
                records[0]["factual_characteristics"]["Тип картины"] = value
                self.assert_invalid(records)

    def test_ki1487_28x35_unconfirmed_picture_types_are_rejected(self) -> None:
        for replacement in ("интерьерная картина", "Тестовое значение"):
            for index in range(3):
                with self.subTest(replacement=replacement, index=index):
                    records = _records_for_artwork("КИ1487")
                    values = ["интерьерная", "настенная", "декоративная"]
                    values[index] = replacement
                    records[0]["factual_characteristics"]["Тип картины"] = values
                    self.assert_invalid(records)
        records = _records_for_artwork("КИ1487")
        records[0]["factual_characteristics"]["Тип картины"] = [
            f"Тестовое значение {number}" for number in range(1, 4)
        ]
        self.assert_invalid(records)

    def test_ki1487_28x35_confirmed_picture_type_order_does_not_matter(self) -> None:
        records = _records_for_artwork("КИ1487")
        records[0]["factual_characteristics"]["Тип картины"] = [
            "декоративная", "настенная", "интерьерная"
        ]
        self.assertEqual(_validate(records)["status"], subject.STATUS)

    def test_ki1487_28x35_duplicate_picture_types_are_rejected(self) -> None:
        for duplicate in ("интерьерная", "Интерьерная!"):
            with self.subTest(duplicate=duplicate):
                records = _records_for_artwork("КИ1487")
                records[0]["factual_characteristics"]["Тип картины"] = [
                    "интерьерная",
                    duplicate,
                    "настенная",
                ]
                self.assert_invalid(records)

    def test_ki1487_picture_type_gate_uses_parsed_size_and_seller_type_case(self) -> None:
        for artwork_key in ("КИ1487", "ки1487", "Ки1487"):
            for separator in ("х", "x", "×", " x "):
                with self.subTest(artwork_key=artwork_key, separator=separator):
                    records = _records_for_artwork(artwork_key)
                    records[0]["seller_article"] = f"{artwork_key}(28{separator}35)"
                    records[0]["size"] = "28×35"
                    self.assert_invalid(records)
                    records[0]["factual_characteristics"]["Тип картины"] = [
                        "интерьерная",
                        "настенная",
                        "декоративная",
                    ]
                    self.assertEqual(_validate(records)["status"], subject.STATUS)

    def test_other_artworks_keep_optional_picture_type_and_maximum_three(self) -> None:
        for artwork_key in ("КИ1486", "КИ1488", "КИ14870", "КИ9000"):
            for count in (None, 1, 2, 3, 4):
                with self.subTest(artwork_key=artwork_key, count=count):
                    records = _records_for_artwork(artwork_key)
                    if count is not None:
                        records[0]["factual_characteristics"]["Тип картины"] = [
                            f"Тестовое значение {number}"
                            for number in range(1, count + 1)
                        ]
                    if count == 4:
                        self.assert_invalid(records)
                    else:
                        self.assertEqual(_validate(records)["status"], subject.STATUS)

    def test_other_ki1487_size_keeps_optional_picture_type_and_maximum_three(self) -> None:
        for count in (None, 1, 2, 3, 4):
            with self.subTest(count=count):
                records = _records_for_artwork("КИ1487")
                records[0]["factual_characteristics"]["Тип картины"] = [
                    "интерьерная",
                    "настенная",
                    "декоративная",
                ]
                if count is not None:
                    records[1]["factual_characteristics"]["Тип картины"] = [
                        f"Тестовое значение {number}"
                        for number in range(1, count + 1)
                    ]
                if count == 4:
                    self.assert_invalid(records)
                else:
                    self.assertEqual(_validate(records)["status"], subject.STATUS)

    def test_required_standard_fact_is_rejected_when_missing_or_wrong(self) -> None:
        mutations = (
            ("Количество картин", 2),
            ("Материал холста", "Натуральный холст"),
            ("Техника исполнения", "Масло"),
            ("Страна производства", "Не указано"),
        )
        for field, value in mutations:
            with self.subTest(field=field):
                records = _valid_records()
                records[0]["factual_characteristics"][field] = value
                self.assert_invalid(records)

    def test_missing_required_source_reference_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["source_refs"] = list(subject.REQUIRED_RULE_SOURCE_REFS[:-1])
        self.assert_invalid(records)

    def test_prohibited_product_claim_in_query_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["seo_queries"] = _seo_queries("проверяемый городской сюжет")
        records[0]["seo_queries"][0] = "вертикальный городской постер"
        self.assert_invalid(records)

    def test_query_exactly_repeating_characteristic_is_rejected(self) -> None:
        records = _valid_records()
        records[0]["seo_queries"] = _seo_queries("проверяемый городской сюжет")
        records[0]["seo_queries"][0] = "города и страны"
        self.assert_invalid(records)

    def test_unicode_composition_does_not_create_name_difference(self) -> None:
        records = _valid_records()
        records[0]["marketplace_name"] = "Картина Йога городской сюжет"
        records[1]["marketplace_name"] = "Картина И\u0306ога городской сюжет"
        self.assert_invalid(records)

    def test_invisible_format_character_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["description"] = "Городское\u200bописание"
        self.assert_invalid(records)

    def test_punctuation_only_change_does_not_create_difference(self) -> None:
        records = _valid_records()
        records[0]["description"] = "Городское описание: один пример."
        records[1]["description"] = "Городское описание — один пример!"
        self.assert_invalid(records)

    def test_mixed_latin_cyrillic_word_is_rejected(self) -> None:
        records = _valid_records()
        records[1]["description"] = "Xолст и городской сюжет"
        self.assert_invalid(records)

    def test_non_latin_non_cyrillic_letters_are_rejected(self) -> None:
        records = _valid_records()
        records[1]["marketplace_name"] = "ΝΝΝ"
        self.assert_invalid(records)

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
