"""Read-only проверка коммерческих паспортов размеров одной картины.

Проверка ничего не создаёт и не назначает. Она отклоняет механически
скопированные профили, несвязанные источники, недопустимые значения
структурированных полей и группы, нарушающие формальные ограничения.
Смысловая релевантность SEO и баланс полного каталога проверяются отдельно.
"""

from __future__ import annotations

import json
import re
import unicodedata


VERSION = "1.8"
STATUS = "PASS_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS"
ERROR_CODE = "SSP001_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS_INVALID"
MAX_MARKETPLACE_NAME_LENGTH = 60
MIN_ACTIVE_SEO_QUERY_COUNT = 20
MAX_ACTIVE_SEO_QUERY_COUNT = 30
RECOMMENDED_ARTWORK_SEO_POOL_RANGE = (30, 60)
RECOMMENDED_SEO_RESERVE_RANGE = (10, 20)
PREFERRED_GROUP_MEMBER_COUNT = 28
MAX_GROUP_MEMBER_COUNT = 30
SUPPORTED_SELLER_TYPES = frozenset({"КИ"})
KI1487_28X35_PICTURE_TYPE_VALUES = frozenset(
    {"интерьерная", "настенная", "декоративная"}
)

REQUIRED_EXACT_THREE_ADAPTIVE_FIELDS = (
    "Наименование картины",
    "Назначение подарка",
    "Повод",
    "Особенности картины",
)
GIFT_RECIPIENT_VALUES = frozenset(
    {
        "Бабушке",
        "Брату",
        "Дедушке",
        "Для ребёнка",
        "Другу",
        "Коллеге для него",
        "Коллеге для неё",
        "Любимой",
        "Любимому",
        "Маме",
        "Папе",
        "Подруге",
        "Преподавателю",
        "Сестре",
    }
)
OCCASION_VALUES = frozenset(
    {
        "1 апреля",
        "1 сентября",
        "23 февраля",
        "8 марта",
        "9 мая",
        "Ураза-байрам",
        "Выпускной",
        "Киндер пати",
        "День святого Валентина",
        "День матери",
        "День рождения",
        "День учителя",
        "Именины",
        "Крещение",
        "Масленица",
        "Новоселье",
        "Новый год",
        "Пасха",
        "Просто так",
        "Рождение ребёнка",
        "Свадьба",
        "Юбилей",
    }
)
PICTURE_SUBJECT_VALUES = frozenset(
    {
        "абстракция",
        "аниме",
        "арт",
        "архитектура",
        "города и страны",
        "графика",
        "детский",
        "динозавры",
        "еда и напитки",
        "животные",
        "интерьеры",
        "карты",
        "карты игральные",
        "кино",
        "коллаж",
        "комиксы",
        "компьютерные игры",
        "космос",
        "люди",
        "морская тематика",
        "музыка",
        "мультфильмы и сказки",
        "надпись",
        "насекомые",
        "натюрморт",
        "пейзаж",
        "подводный мир",
        "портрет",
        "праздники",
        "птицы",
        "путешествия",
        "религия",
        "рептилии",
        "ретро",
        "спорт",
        "транспорт",
        "фотография",
        "фэнтези",
        "цветы и растения",
        "юмор",
    }
)

# Подтверждённый владельцем внутренний словарь HOLSTORY. Поле содержит ровно
# три значения; «с креплением» обязательно для каждой позиции и служит
# внутренним фильтром. Остальные два значения выбираются по факту товара.
MANDATORY_FEATURE_VALUE = "с креплением"
CONFIRMED_FEATURE_VALUES = frozenset(
    {
        MANDATORY_FEATURE_VALUE,
        "Галерейная натяжка",
        "Готова к размещению на стене",
        "Влагостойкая поверхность",
        "Вертикальный формат",
        "Горизонтальный формат",
        "Квадратный формат",
        "Изображение продолжается по бокам",
        "Высокая детализация изображения",
        "на подрамнике",
        "на деревянном подрамнике",
    }
)
MUTUALLY_EXCLUSIVE_FEATURE_GROUPS = (
    frozenset(
        {
            "Галерейная натяжка",
            "Изображение продолжается по бокам",
        }
    ),
    frozenset({"на подрамнике", "на деревянном подрамнике"}),
)

REQUIRED_RULE_SOURCE_REFS = (
    "HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/"
    "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md",
    "HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/"
    "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.17.md",
    "HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/"
    "HOLSTORY_KNOWLEDGE_INDEX_v1.10.md",
    "HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/"
    "HOLSTORY_KNOWLEDGE_INDEX_v1.11.md",
    "HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/"
    "HOLSTORY_Production_Rules_v1.8.md",
    "HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/"
    "HOLSTORY_Production_Rules_v1.9.md",
    "HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/"
    "HOLSTORY_Production_Rules_v1.10.md",
    "HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/"
    "HOLSTORY_Production_Rules_v1.11.md",
    "HOLSTORY_AI_KNOWLEDGE/05_HOLSTORY_SEO/Approved/"
    "HOLSTORY_SEO_Standard_v1.3.md",
    "HOLSTORY_AI_KNOWLEDGE/05_HOLSTORY_SEO/Approved/"
    "HOLSTORY_SEO_Standard_v1.4.md",
    "HOLSTORY_AI_KNOWLEDGE/05_HOLSTORY_SEO/Approved/"
    "HOLSTORY_SEO_Standard_v1.5.md",
    "HOLSTORY_AI_KNOWLEDGE/06_HOLSTORY_QA/Approved/"
    "HOLSTORY_Card_QA_Checklist_v1.4.md",
    "HOLSTORY_AI_KNOWLEDGE/06_HOLSTORY_QA/Approved/"
    "HOLSTORY_Card_QA_Checklist_v1.5.md",
    "HOLSTORY_AI_KNOWLEDGE/06_HOLSTORY_QA/Approved/"
    "HOLSTORY_Card_QA_Checklist_v1.6.md",
    "HOLSTORY_AI_KNOWLEDGE/06_HOLSTORY_QA/Approved/"
    "HOLSTORY_Card_QA_Checklist_v1.7.md",
    "decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md",
    "decisions/2026-09-01-grouping-rules-continuity-and-catalog-validator.md",
    "pipeline/recovered_seo_documents_v1.json",
    "pipeline/recovered_seo_documents_v2.json",
)

REQUIRED_FACTUAL_FIELDS = frozenset(
    {
        "Бренд",
        "Категория продавца",
        "Рисунок картины",
        "Количество картин",
        "Материал основы картины",
        "Материал холста",
        "Техника исполнения",
        "Страна производства",
        "Комплектация",
    }
)
MAXIMUM_FACTUAL_VALUE_COUNTS = {
    "Рисунок картины": 1,
    "Количество картин": 3,
    "Материал основы картины": 3,
    "Материал холста": 3,
    "Тип картины": 3,
    "Комплектация": 12,
    "Цвет": 5,
}
PROHIBITED_SEO_CLAIMS = (
    "постер",
    "ручная работа",
    "картина маслом",
    "масляная живопись",
    "акриловая живопись",
    "натуральный холст",
    "хлопковый холст",
    "льняной холст",
    "3d",
    "5d",
    "кристаллы",
    "стразы",
    "паспарту",
)

REQUIRED_FIELDS = frozenset(
    {
        "artwork_key",
        "seller_article",
        "size",
        "marketplace_name",
        "description",
        "seo_queries",
        "adaptive_characteristics",
        "factual_characteristics",
        "group_key",
        "neighbor_seller_articles",
        "source_refs",
    }
)

_ARTICLE = re.compile(
    r"^(?P<artwork>[^()]+)\((?P<width>[1-9][0-9]*)\s*[хx×]\s*"
    r"(?P<height>[1-9][0-9]*)\)$"
)
_SIZE = re.compile(
    r"^(?P<width>[1-9][0-9]*)\s*[хx×]\s*(?P<height>[1-9][0-9]*)$"
)
_SELLER_TYPE = re.compile(r"^(КИД|КИП|КТ|КИ)", re.IGNORECASE)
_CONFUSABLE_TRANSLATION = str.maketrans(
    {
        "а": "a",
        "в": "b",
        "е": "e",
        "к": "k",
        "м": "m",
        "н": "h",
        "о": "o",
        "р": "p",
        "с": "c",
        "т": "t",
        "у": "y",
        "х": "x",
    }
)
_RUSSIAN_ALPHABET = frozenset("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")


class SizeSpecificCommercialPassportError(ValueError):
    """Единая fail-closed ошибка недопустимого размерного пакета."""

    def __init__(self) -> None:
        self.code = ERROR_CODE
        super().__init__(self.code)


def _error() -> SizeSpecificCommercialPassportError:
    return SizeSpecificCommercialPassportError()


def _text(value: object, maximum: int = 4000) -> str:
    if type(value) is not str:
        raise _error()
    result = value.strip()
    if not result or result != value or len(result) > maximum:
        raise _error()
    return result


def _normalized_size(value: object) -> str:
    text = _text(value, 20)
    match = _SIZE.fullmatch(text)
    if match is None:
        raise _error()
    return f"{match.group('width')}х{match.group('height')}"


def _article_parts(value: object) -> tuple[str, str]:
    text = _text(value, 160)
    match = _ARTICLE.fullmatch(text)
    if match is None:
        raise _error()
    return (
        _text(match.group("artwork"), 120),
        f"{match.group('width')}х{match.group('height')}",
    )


def _seller_type(artwork_key: object) -> str:
    text = _text(artwork_key, 120)
    match = _SELLER_TYPE.match(text)
    if match is None:
        raise _error()
    return match.group(1).upper()


def _text_sequence(
    value: object,
    *,
    maximum: int = 300,
    allow_empty: bool = False,
) -> tuple[str, ...]:
    if type(value) not in (list, tuple) or (not value and not allow_empty):
        raise _error()
    result = tuple(_text(item, maximum) for item in value)
    if len(result) != len(set(result)):
        raise _error()
    return result


def _checked_mapping(value: object) -> dict[str, object]:
    if type(value) is not dict or not value:
        raise _error()
    for key, item in value.items():
        _text(key, 160)
        if item is None or item == "" or item == [] or item == {}:
            raise _error()
    try:
        json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError):
        raise _error() from None
    return value


def _fingerprint(value: object) -> str:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except (TypeError, ValueError):
        raise _error() from None


def _canonical_text(value: object, maximum: int = 4000) -> str:
    """Убрать косметические различия Unicode, регистра и пунктуации."""

    normalized = unicodedata.normalize("NFKC", _text(value, maximum))
    for character in normalized:
        category = unicodedata.category(character)
        if category in {"Cf", "Cs", "Co"} or (
            category == "Cc" and character not in "\t\n\r"
        ):
            raise _error()
    normalized = normalized.casefold()
    for token in re.findall(r"\w+", normalized, flags=re.UNICODE):
        scripts: set[str] = set()
        for character in token:
            if not character.isalpha():
                continue
            if "a" <= character <= "z":
                scripts.add("LATIN")
            elif character in _RUSSIAN_ALPHABET:
                scripts.add("CYRILLIC")
            else:
                raise _error()
        if len(scripts) > 1:
            raise _error()
    normalized = re.sub(
        r"(?<=[0-9])\s*[хx×]\s*(?=[0-9])",
        "x",
        normalized,
    )
    normalized = normalized.translate(_CONFUSABLE_TRANSLATION)
    result = re.sub(r"[\W_]+", "", normalized, flags=re.UNICODE)
    if not result:
        raise _error()
    return result


def _canonical_allowed(values: object) -> frozenset[str]:
    if type(values) not in (set, frozenset, list, tuple):
        raise _error()
    return frozenset(_canonical_text(value, 500) for value in values)


def _canonical_adaptive_characteristics(value: object) -> dict[str, list[str]]:
    """Привести адаптивные характеристики к единой текстовой схеме."""

    mapping = _checked_mapping(value)
    result: dict[str, list[str]] = {}
    for key, raw_values in mapping.items():
        canonical_key = _canonical_text(key, 160)
        if canonical_key in result:
            raise _error()
        if type(raw_values) is str:
            values = (raw_values,)
        elif type(raw_values) in (list, tuple) and raw_values:
            if any(type(item) is not str for item in raw_values):
                raise _error()
            values = tuple(raw_values)
        else:
            raise _error()
        canonical_values = sorted(
            _canonical_text(item, 500) for item in values
        )
        if len(canonical_values) != len(set(canonical_values)):
            raise _error()
        result[canonical_key] = canonical_values
    return result


def _require_exact_three(
    mapping: dict[str, object],
    field: str,
    allowed_values: object,
) -> tuple[str, ...]:
    if field not in mapping or type(mapping[field]) not in (list, tuple):
        raise _error()
    values = _text_sequence(mapping[field], maximum=500)
    if len(values) != 3:
        raise _error()
    canonical = tuple(_canonical_text(value, 500) for value in values)
    if len(canonical) != len(set(canonical)):
        raise _error()
    if not set(canonical).issubset(_canonical_allowed(allowed_values)):
        raise _error()
    return canonical


def _require_exact_three_open_text(
    mapping: dict[str, object],
    field: str,
) -> tuple[str, ...]:
    """Проверить три разных текстовых значения без закрытого словаря WB."""

    if field not in mapping or type(mapping[field]) not in (list, tuple):
        raise _error()
    values = _text_sequence(mapping[field], maximum=500)
    if len(values) != 3:
        raise _error()
    canonical = tuple(_canonical_text(value, 500) for value in values)
    if len(canonical) != len(set(canonical)):
        raise _error()
    return values


def _factual_text_values(value: object, maximum: int) -> tuple[str, ...]:
    if type(value) is str:
        values = (_text(value, 500),)
    elif type(value) in (list, tuple) and value:
        if any(type(item) is not str for item in value):
            raise _error()
        values = tuple(_text(item, 500) for item in value)
    else:
        raise _error()
    if len(values) > maximum:
        raise _error()
    canonical = tuple(_canonical_text(item, 500) for item in values)
    if len(canonical) != len(set(canonical)):
        raise _error()
    return canonical


def _single_factual_value(mapping: dict[str, object], field: str) -> str:
    values = _factual_text_values(mapping[field], 1)
    return values[0]


def _validate_factual_characteristics(
    value: object,
) -> tuple[dict[str, object], frozenset[str]]:
    mapping = _checked_mapping(value)
    if not REQUIRED_FACTUAL_FIELDS.issubset(mapping):
        raise _error()

    if _single_factual_value(mapping, "Бренд") != _canonical_text("Holstory"):
        raise _error()
    if _single_factual_value(mapping, "Категория продавца") != _canonical_text(
        "Картины"
    ):
        raise _error()

    if type(mapping["Рисунок картины"]) is not str:
        raise _error()
    picture = _single_factual_value(mapping, "Рисунок картины")
    if picture not in _canonical_allowed(PICTURE_SUBJECT_VALUES):
        raise _error()

    quantity = mapping["Количество картин"]
    if type(quantity) is int:
        if quantity != 1:
            raise _error()
    elif type(quantity) is str:
        if _canonical_text(quantity, 40) not in {"1", _canonical_text("1 шт.")}:
            raise _error()
    else:
        raise _error()

    base = set(_factual_text_values(mapping["Материал основы картины"], 3))
    if not {
        _canonical_text("дерево"),
        _canonical_text("синтетический холст"),
    }.issubset(base):
        raise _error()
    if _canonical_text("полиэстер") not in set(
        _factual_text_values(mapping["Материал холста"], 3)
    ):
        raise _error()
    if _canonical_text("цифровая печать") not in set(
        _factual_text_values(mapping["Техника исполнения"], 3)
    ):
        raise _error()
    if _canonical_text("Россия") not in set(
        _factual_text_values(mapping["Страна производства"], 3)
    ):
        raise _error()

    flattened: set[str] = set()
    for field, maximum in MAXIMUM_FACTUAL_VALUE_COUNTS.items():
        if field not in mapping or field == "Количество картин":
            continue
        flattened.update(_factual_text_values(mapping[field], maximum))
    for field in (
        "Бренд",
        "Категория продавца",
        "Техника исполнения",
        "Страна производства",
    ):
        flattened.update(_factual_text_values(mapping[field], 3))
    return mapping, frozenset(flattened)


def _has_prohibited_seo_claim(value: str) -> bool:
    canonical = _canonical_text(value)
    return any(
        _canonical_text(claim, 120) in canonical
        for claim in PROHIBITED_SEO_CLAIMS
    )


def validate_size_specific_commercial_passports(
    records: object,
    expected_sizes: object,
) -> dict[str, object]:
    """Проверить полный размерный пакет одной картины без записи на диск."""

    try:
        if type(records) not in (list, tuple) or type(expected_sizes) not in (
            list,
            tuple,
        ):
            raise _error()
        normalized_expected = tuple(
            _normalized_size(size) for size in expected_sizes
        )
        if (
            len(normalized_expected) < 2
            or len(normalized_expected) != len(set(normalized_expected))
            or len(records) != len(normalized_expected)
        ):
            raise _error()

        artwork_keys: list[str] = []
        seller_articles: list[str] = []
        sizes: list[str] = []
        names: list[str] = []
        descriptions: list[str] = []
        seo_fingerprints: list[str] = []
        seo_query_counts: list[int] = []
        characteristic_fingerprints: list[str] = []
        group_keys: list[str] = []
        neighbor_artwork_fingerprints: list[str] = []
        group_member_counts: list[int] = []

        for record in records:
            if type(record) is not dict or set(record) != REQUIRED_FIELDS:
                raise _error()

            artwork_key = _text(record["artwork_key"], 120)
            seller_article = _text(record["seller_article"], 160)
            article_artwork, article_size = _article_parts(seller_article)
            size = _normalized_size(record["size"])
            if artwork_key != article_artwork or size != article_size:
                raise _error()
            seller_type = _seller_type(artwork_key)
            if seller_type not in SUPPORTED_SELLER_TYPES:
                raise _error()

            marketplace_name = _text(
                record["marketplace_name"], MAX_MARKETPLACE_NAME_LENGTH
            )
            if re.search(r"(?iu)(?<![\w])holstory(?![\w])", marketplace_name):
                raise _error()
            if _has_prohibited_seo_claim(marketplace_name):
                raise _error()

            description = _text(record["description"], 4000)
            seo_queries = _text_sequence(record["seo_queries"], maximum=300)
            if not (
                MIN_ACTIVE_SEO_QUERY_COUNT
                <= len(seo_queries)
                <= MAX_ACTIVE_SEO_QUERY_COUNT
            ):
                raise _error()
            canonical_queries = tuple(
                _canonical_text(value, 300) for value in seo_queries
            )
            if len(canonical_queries) != len(set(canonical_queries)):
                raise _error()
            if any(_has_prohibited_seo_claim(value) for value in seo_queries):
                raise _error()
            if _canonical_text(marketplace_name, MAX_MARKETPLACE_NAME_LENGTH) in set(
                canonical_queries
            ):
                raise _error()

            adaptive_characteristics = _checked_mapping(
                record["adaptive_characteristics"]
            )
            if _canonical_text("Праздники") in {
                _canonical_text(key, 160) for key in adaptive_characteristics
            }:
                raise _error()
            artwork_name_values = _require_exact_three_open_text(
                adaptive_characteristics,
                "Наименование картины",
            )
            if any(_has_prohibited_seo_claim(value) for value in artwork_name_values):
                raise _error()
            _require_exact_three(
                adaptive_characteristics,
                "Назначение подарка",
                GIFT_RECIPIENT_VALUES,
            )
            _require_exact_three(
                adaptive_characteristics,
                "Повод",
                OCCASION_VALUES,
            )
            feature_values = _require_exact_three(
                adaptive_characteristics,
                "Особенности картины",
                CONFIRMED_FEATURE_VALUES,
            )
            if _canonical_text(MANDATORY_FEATURE_VALUE) not in feature_values:
                raise _error()
            feature_value_set = set(feature_values)
            if any(
                len(feature_value_set & _canonical_allowed(group)) > 1
                for group in MUTUALLY_EXCLUSIVE_FEATURE_GROUPS
            ):
                raise _error()
            canonical_adaptive = _canonical_adaptive_characteristics(
                adaptive_characteristics
            )
            adaptive_values = frozenset(
                item
                for values in canonical_adaptive.values()
                for item in values
            )

            _facts, factual_values = _validate_factual_characteristics(
                record["factual_characteristics"]
            )
            # Решение 2026-09-03-pilot-flowers-vases-and-impasto-separation.md:
            # утверждённая тройка относится только к КИ1487(28х35).
            # Проверка не заменяет техническую сверку актуальной карточки WB.
            if (artwork_key.upper(), size) == ("КИ1487", "28х35"):
                _require_exact_three(
                    _facts, "Тип картины", KI1487_28X35_PICTURE_TYPE_VALUES
                )
            if set(canonical_queries) & (set(adaptive_values) | set(factual_values)):
                raise _error()

            group_key = _text(record["group_key"], 200)
            source_refs = _text_sequence(record["source_refs"], maximum=500)
            if not set(REQUIRED_RULE_SOURCE_REFS).issubset(source_refs):
                raise _error()

            neighbor_articles = _text_sequence(
                record["neighbor_seller_articles"],
                maximum=160,
                allow_empty=True,
            )
            neighbor_artworks: list[str] = []
            for neighbor_article in neighbor_articles:
                neighbor_artwork, neighbor_size = _article_parts(neighbor_article)
                if (
                    neighbor_size != size
                    or neighbor_artwork == artwork_key
                    or _seller_type(neighbor_artwork) != seller_type
                ):
                    raise _error()
                neighbor_artworks.append(neighbor_artwork)
            if len(neighbor_artworks) != len(set(neighbor_artworks)):
                raise _error()
            canonical_neighbor_artworks = tuple(
                _canonical_text(value, 120) for value in neighbor_artworks
            )
            if len(canonical_neighbor_artworks) != len(
                set(canonical_neighbor_artworks)
            ):
                raise _error()
            group_member_count = 1 + len(canonical_neighbor_artworks)
            if group_member_count > MAX_GROUP_MEMBER_COUNT:
                raise _error()

            artwork_keys.append(artwork_key)
            seller_articles.append(seller_article)
            sizes.append(size)
            names.append(
                _canonical_text(
                    marketplace_name,
                    MAX_MARKETPLACE_NAME_LENGTH,
                )
            )
            descriptions.append(_canonical_text(description, 4000))
            seo_fingerprints.append(_fingerprint(sorted(canonical_queries)))
            seo_query_counts.append(len(seo_queries))
            characteristic_fingerprints.append(
                _fingerprint(canonical_adaptive)
            )
            group_keys.append(_canonical_text(group_key, 200))
            neighbor_artwork_fingerprints.append(
                _fingerprint(sorted(canonical_neighbor_artworks))
            )
            group_member_counts.append(group_member_count)

        unique_fields = (
            artwork_keys,
            seller_articles,
            sizes,
            names,
            descriptions,
            seo_fingerprints,
            characteristic_fingerprints,
            group_keys,
            neighbor_artwork_fingerprints,
        )
        if len(set(artwork_keys)) != 1:
            raise _error()
        if set(sizes) != set(normalized_expected):
            raise _error()
        if any(len(values) != len(set(values)) for values in unique_fields[1:]):
            raise _error()

        return {
            "version": VERSION,
            "status": STATUS,
            "artwork_key": artwork_keys[0],
            "size_profile_count": len(records),
            "seller_article_count": len(set(seller_articles)),
            "group_count": len(set(group_keys)),
            "neighbor_set_count": len(set(neighbor_artwork_fingerprints)),
            "seo_profile_count": len(set(seo_fingerprints)),
            "active_seo_query_min": MIN_ACTIVE_SEO_QUERY_COUNT,
            "active_seo_query_max": MAX_ACTIVE_SEO_QUERY_COUNT,
            "seo_query_counts": seo_query_counts,
            "recommended_artwork_seo_pool_range": list(
                RECOMMENDED_ARTWORK_SEO_POOL_RANGE
            ),
            "recommended_seo_reserve_range": list(
                RECOMMENDED_SEO_RESERVE_RANGE
            ),
            "artwork_seo_pool_has_hard_maximum": False,
            "adaptive_characteristic_profile_count": len(
                set(characteristic_fingerprints)
            ),
            "required_exact_three_fields": list(
                REQUIRED_EXACT_THREE_ADAPTIVE_FIELDS
            ),
            "mandatory_feature_value": MANDATORY_FEATURE_VALUE,
            "confirmed_feature_values": sorted(CONFIRMED_FEATURE_VALUES),
            "supported_seller_types": sorted(SUPPORTED_SELLER_TYPES),
            "preferred_group_member_count": PREFERRED_GROUP_MEMBER_COUNT,
            "max_group_member_count": MAX_GROUP_MEMBER_COUNT,
            "group_member_counts": group_member_counts,
            "groups_at_preferred_count": sum(
                count == PREFERRED_GROUP_MEMBER_COUNT
                for count in group_member_counts
            ),
            "group_catalog_validation_required": True,
            "group_catalog_validation_executed": False,
            "catalog_group_validator_required": True,
            "catalog_group_validator_executed": False,
            "orientation_pool_validation_required": True,
            "orientation_pool_validation_executed": False,
            "whole_catalog_membership_validation_required": True,
            "whole_catalog_membership_validation_executed": False,
            "manual_seo_semantic_review_required": True,
            "artwork_name_search_evidence_manual_review_required": True,
            "artwork_seo_pool_review_required": True,
            "seo_reserve_and_prohibited_review_required": True,
            "files_written": False,
            "render_executed": False,
            "wb_action_executed": False,
        }
    except SizeSpecificCommercialPassportError:
        raise
    except Exception:
        raise _error() from None
