"""Read-only проверка отдельных коммерческих паспортов для размеров картины.

Проверка не создаёт паспорта и не назначает значения. Она только отклоняет
пакет, если размерные артикулы были получены механическим копированием одного
SEO, одного набора адаптивных характеристик, одной группы или одного состава
соседей.
"""

from __future__ import annotations

import json
import re
import unicodedata


VERSION = "1.1"
STATUS = "PASS_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS"
ERROR_CODE = "SSP001_SIZE_SPECIFIC_COMMERCIAL_PASSPORTS_INVALID"
PREFERRED_GROUP_MEMBER_COUNT = 28
MAX_GROUP_MEMBER_COUNT = 30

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


def _text_sequence(value: object, *, maximum: int = 300) -> tuple[str, ...]:
    if type(value) not in (list, tuple) or not value:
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


def _canonical_adaptive_characteristics(value: object) -> dict[str, list[str]]:
    """Привести адаптивные характеристики к единой текстовой схеме.

    Каждое поле содержит одно текстовое значение или список текстовых значений.
    Одиночная строка и список из одной такой строки считаются одинаковыми.
    Числовые и вложенные структуры относятся к фактическому блоку и здесь
    отклоняются.
    """

    if type(value) is not dict or not value:
        raise _error()
    result: dict[str, list[str]] = {}
    for key, raw_values in value.items():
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


def validate_size_specific_commercial_passports(
    records: object,
    expected_sizes: object,
) -> dict[str, object]:
    """Проверить полный размерный пакет одной картины без записи на диск.

    Повтор отдельных правдивых фактов разрешён. Запрещено точное повторение
    коммерческого имени, описания, всего SEO-набора, всего набора адаптивных
    характеристик, внутренней группы или состава соседних картин.
    """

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

            marketplace_name = _text(record["marketplace_name"], 500)
            description = _text(record["description"], 4000)
            seo_queries = _text_sequence(record["seo_queries"], maximum=300)
            canonical_queries = tuple(
                _canonical_text(value, 300) for value in seo_queries
            )
            if len(canonical_queries) != len(set(canonical_queries)):
                raise _error()
            adaptive_characteristics = _checked_mapping(
                record["adaptive_characteristics"]
            )
            _checked_mapping(record["factual_characteristics"])
            group_key = _text(record["group_key"], 200)
            _text_sequence(record["source_refs"], maximum=500)

            neighbor_articles = _text_sequence(
                record["neighbor_seller_articles"], maximum=160
            )
            neighbor_artworks: list[str] = []
            for neighbor_article in neighbor_articles:
                neighbor_artwork, neighbor_size = _article_parts(neighbor_article)
                if neighbor_size != size or neighbor_artwork == artwork_key:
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
            names.append(_canonical_text(marketplace_name, 500))
            descriptions.append(_canonical_text(description, 4000))
            seo_fingerprints.append(
                _fingerprint(sorted(canonical_queries))
            )
            characteristic_fingerprints.append(
                _fingerprint(
                    _canonical_adaptive_characteristics(
                        adaptive_characteristics
                    )
                )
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
            "adaptive_characteristic_profile_count": len(
                set(characteristic_fingerprints)
            ),
            "preferred_group_member_count": PREFERRED_GROUP_MEMBER_COUNT,
            "max_group_member_count": MAX_GROUP_MEMBER_COUNT,
            "group_member_counts": group_member_counts,
            "groups_at_preferred_count": sum(
                count == PREFERRED_GROUP_MEMBER_COUNT
                for count in group_member_counts
            ),
            "files_written": False,
            "render_executed": False,
            "wb_action_executed": False,
        }
    except SizeSpecificCommercialPassportError:
        raise
    except Exception:
        raise _error() from None
