from __future__ import annotations

import hashlib
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping


VISUAL_CONFIG_ENV = "HOLSTORY_VISUAL_CONFIG"
PROJECT_CONFIG_ENV = "HOLSTORY_PROJECT_CONFIG"
PROJECT_OVERLAY_ENV = "HOLSTORY_PROJECT_OVERLAY"
PRODUCT_DATA_ENV = "HOLSTORY_PRODUCT_DATA"
RUNTIME_ROOT_ENV = "HOLSTORY_RUNTIME_ROOT"
GENERATION_LIFECYCLE = "BLOCKED_PENDING_REVIEWED_GEOMETRY_RENDER_HANDOFF"

WINDOWS_FORBIDDEN_FILENAME_CHARACTERS = frozenset('<>:"/\\|?*')

PROJECT_OVERLAY_KEYS = frozenset(
    {
        "repository_root",
        "input_directory",
        "output_directory_preview",
        "output_directory_release",
    }
)


class ConfigurationError(ValueError):
    """Raised when local configuration is missing, invalid, or unsafe."""


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ConfigurationError("configuration contains a duplicate JSON key")
        result[key] = value
    return result


def enforce_stabilization_execution_lock(*, validate_config_only: bool) -> None:
    """Permit validation while blocking every output-producing entry point."""

    if not validate_config_only:
        raise ConfigurationError(
            "generator execution is blocked until exact geometry, per-size "
            "source allocation, slide geometry certification, and independent "
            "visual QA are accepted"
        )


def run_cli_safely(main_function: Callable[[], None]) -> int:
    """Run a CLI without exposing chained configuration values or local paths."""

    try:
        main_function()
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    return 0


@dataclass(frozen=True)
class ConfigSelection:
    name: str
    path: Path | None
    source: str


@dataclass(frozen=True)
class ConfigBundle:
    visual: ConfigSelection
    project: ConfigSelection
    project_overlay: ConfigSelection
    product_data: ConfigSelection
    runtime_root: Path
    runtime_root_source: str


def _resolve_from_root(value: str | Path, root: Path) -> Path:
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    return candidate.resolve()


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _find_worktree_root(source_root: Path) -> Path | None:
    for candidate in (source_root, *source_root.parents):
        if (candidate / ".git").exists():
            return candidate.resolve()
    return None


def select_config(
    *,
    name: str,
    source_root: Path,
    explicit: str | Path | None,
    environment_name: str,
    default_name: str,
    required: bool,
) -> ConfigSelection:
    """Select one config path without enumerating or exposing environment values."""

    source_root = source_root.resolve()
    explicit_text = str(explicit).strip() if explicit is not None else ""
    environment_text = os.environ.get(environment_name, "").strip()

    if explicit_text:
        raw_path: str | Path = explicit_text
        source = "cli"
    elif environment_text:
        raw_path = environment_text
        source = "environment"
    else:
        raw_path = default_name
        source = "default"

    path = _resolve_from_root(raw_path, source_root)
    if path.is_file():
        return ConfigSelection(name=name, path=path, source=source)

    if source != "default" or required:
        raise ConfigurationError(
            f"{name} configuration is unavailable; provide an existing local file "
            f"through the documented CLI option or {environment_name}"
        )
    return ConfigSelection(name=name, path=None, source="absent")


def select_runtime_root(
    *, source_root: Path, explicit: str | Path | None
) -> tuple[Path, str]:
    """Resolve the local runtime directory without creating it."""

    explicit_text = str(explicit).strip() if explicit is not None else ""
    environment_text = os.environ.get(RUNTIME_ROOT_ENV, "").strip()
    if explicit_text:
        raw_path: str | Path = explicit_text
        source = "cli"
    elif environment_text:
        raw_path = environment_text
        source = "environment"
    else:
        raw_path = ".runtime"
        source = "default"
    source_resolved = source_root.resolve()
    selected = _resolve_from_root(raw_path, source_resolved)
    filesystem_root = Path(selected.anchor).resolve()
    safe_local_root = (source_resolved / ".runtime").resolve()
    worktree_root = _find_worktree_root(source_resolved)
    if selected == filesystem_root:
        raise ConfigurationError("runtime root cannot be a filesystem root")
    if selected != source_resolved and _is_within(source_resolved, selected):
        raise ConfigurationError("runtime root cannot contain the tracked source directory")
    if _is_within(selected, source_resolved) and not _is_within(
        selected, safe_local_root
    ):
        raise ConfigurationError(
            "runtime root inside source must remain under the ignored .runtime directory"
        )
    if (
        worktree_root is not None
        and _is_within(selected, worktree_root)
        and not _is_within(selected, safe_local_root)
    ):
        raise ConfigurationError(
            "runtime root inside the Git worktree must remain under generator/runtime/.runtime"
        )
    return selected, source


def resolve_bundle(
    *,
    source_root: Path,
    visual_config: str | Path | None = None,
    project_config: str | Path | None = None,
    project_overlay: str | Path | None = None,
    product_data: str | Path | None = None,
    runtime_root: str | Path | None = None,
    require_product_data: bool = True,
) -> ConfigBundle:
    runtime_path, runtime_source = select_runtime_root(
        source_root=source_root,
        explicit=runtime_root,
    )
    return ConfigBundle(
        visual=select_config(
            name="visual",
            source_root=source_root,
            explicit=visual_config,
            environment_name=VISUAL_CONFIG_ENV,
            default_name="config.base.json",
            required=True,
        ),
        project=select_config(
            name="project",
            source_root=source_root,
            explicit=project_config,
            environment_name=PROJECT_CONFIG_ENV,
            default_name="project.base.json",
            required=True,
        ),
        project_overlay=select_config(
            name="project overlay",
            source_root=source_root,
            explicit=project_overlay,
            environment_name=PROJECT_OVERLAY_ENV,
            default_name="project.local.json",
            required=False,
        ),
        product_data=select_config(
            name="product data",
            source_root=source_root,
            explicit=product_data,
            environment_name=PRODUCT_DATA_ENV,
            default_name="product_data.local.json",
            required=require_product_data,
        ),
        runtime_root=runtime_path,
        runtime_root_source=runtime_source,
    )


def load_json_object(selection: ConfigSelection) -> dict[str, Any]:
    if selection.path is None:
        raise ConfigurationError(f"{selection.name} configuration is absent")
    try:
        with selection.path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(handle, object_pairs_hook=_unique_json_object)
    except json.JSONDecodeError as exc:
        raise ConfigurationError(
            f"{selection.name} configuration contains invalid JSON "
            f"at line {exc.lineno}, column {exc.colno}"
        ) from exc
    except OSError as exc:
        raise ConfigurationError(
            f"{selection.name} configuration could not be read"
        ) from exc
    if not isinstance(value, dict):
        raise ConfigurationError(
            f"{selection.name} configuration must contain one JSON object"
        )
    return value


def apply_project_overlay(
    project: Mapping[str, Any], overlay: Mapping[str, Any] | None
) -> dict[str, Any]:
    """Apply a shallow operational overlay; authority and layout keys are locked."""

    result = dict(project)
    if overlay is None:
        return result
    unknown = sorted(set(overlay) - PROJECT_OVERLAY_KEYS)
    if unknown:
        raise ConfigurationError(
            "project overlay contains locked or unknown keys: " + ", ".join(unknown)
        )
    result.update(overlay)
    return result


def load_project(bundle: ConfigBundle) -> dict[str, Any]:
    project = load_json_object(bundle.project)
    overlay = (
        load_json_object(bundle.project_overlay)
        if bundle.project_overlay.path is not None
        else None
    )
    return apply_project_overlay(project, overlay)


def validate_current_authority(project: Mapping[str, Any]) -> None:
    """Block legacy size adapters that can override the accepted current matrix."""

    format_overrides = project.get("artwork_format_overrides", {})
    if not isinstance(format_overrides, dict):
        raise ConfigurationError("artwork_format_overrides must be a JSON object")
    if format_overrides:
        raise ConfigurationError(
            "project artwork-format overrides are blocked by the accepted binding contract"
        )
    sources = project.get("size_variant_sources", [])
    if not isinstance(sources, list):
        raise ConfigurationError("size_variant_sources must be a JSON array")
    if sources:
        raise ConfigurationError(
            "legacy size_variant_sources are blocked by the current data-authority contract"
        )
    if project.get("production_canvas") != [1200, 1600]:
        raise ConfigurationError(
            "production_canvas must remain the accepted 1200x1600 marketplace canvas"
        )


def validate_project_path_contract(
    *,
    project: Mapping[str, Any],
    runtime_root: Path,
    source_root: Path,
    repository_root: Path,
    approved_references: Path,
) -> None:
    """Validate every configured read/write path and filename without writing."""

    for key, fallback in (
        ("input_directory", "input"),
        ("output_directory_preview", "output_preview"),
        ("output_directory_release", "output_release"),
    ):
        resolve_contained_child(runtime_root, project.get(key, fallback), key)

    release_readiness = project.get("release_readiness", {})
    if not isinstance(release_readiness, Mapping):
        raise ConfigurationError("release_readiness must be a JSON object")
    resolve_contained_child(
        runtime_root,
        release_readiness.get("ready_directory", "READY_FOR_UPLOAD"),
        "release_readiness.ready_directory",
    )

    catalog_diversity = project.get("catalog_diversity", {})
    if not isinstance(catalog_diversity, Mapping):
        raise ConfigurationError("catalog_diversity must be a JSON object")
    resolve_contained_child(
        runtime_root,
        catalog_diversity.get("variant_directory", "HERO_VARIANTS"),
        "catalog_diversity.variant_directory",
    )
    candidates = catalog_diversity.get("candidates", [])
    if not isinstance(candidates, list):
        raise ConfigurationError("catalog_diversity.candidates must be a JSON array")
    for candidate in candidates:
        if not isinstance(candidate, Mapping):
            raise ConfigurationError("catalog_diversity candidate must be a JSON object")
        safe_filename_component(candidate.get("code", ""), "catalog candidate code")

    slides = project.get("slides")
    if not isinstance(slides, list):
        raise ConfigurationError("slides must be a JSON array")
    for slide in slides:
        if not isinstance(slide, Mapping):
            raise ConfigurationError("each slide must be a JSON object")
        variants = slide.get("format_variants", {})
        if not isinstance(variants, Mapping):
            raise ConfigurationError("slide.format_variants must be a JSON object")
        definitions = [dict(slide)]
        for variant in variants.values():
            if not isinstance(variant, Mapping):
                raise ConfigurationError("each format variant must be a JSON object")
            definitions.append({**slide, **variant})
        for definition in definitions:
            safe_filename_component(
                str(definition.get("render_id") or definition.get("id", "")).zfill(2),
                "slide output id",
            )
            safe_filename_component(definition.get("name", ""), "slide name")
            for path_key, scope_key in (
                ("template", "template_scope"),
                ("lighting_template", "lighting_template_scope"),
            ):
                configured = definition.get(path_key)
                if configured in (None, ""):
                    if path_key == "template" and definition.get("enabled", False):
                        raise ConfigurationError("enabled slide must declare a template")
                    continue
                scope = definition.get(scope_key)
                base = source_root if scope == "local" else approved_references
                resolve_contained_child(base, configured, f"slide.{path_key}")

    # Revalidate repository artifacts here so the one permitted CLI path has a
    # single, explicit no-write contract covering both operational and source data.
    resolve_contained_child(
        repository_root,
        project.get("approved_reference_directory"),
        "approved_reference_directory",
    )
    resolve_contained_child(
        repository_root,
        project.get("product_registry"),
        "product_registry",
    )


def resolve_contained_child(base: Path, value: object, label: str) -> Path:
    """Resolve a repository artifact and reject absolute paths or traversal."""

    text_value = str(value or "")
    candidate = Path(text_value)
    if not text_value or candidate.is_absolute():
        raise ConfigurationError(f"{label} must be a non-empty relative path")
    base_resolved = base.resolve()
    resolved = (base_resolved / candidate).resolve()
    if resolved == base_resolved:
        raise ConfigurationError(f"{label} must name a child below its base directory")
    try:
        resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ConfigurationError(f"{label} must remain inside repository_root") from exc
    return resolved


def require_contained_path(base: Path, candidate: Path, label: str) -> Path:
    """Accept an existing resolved path only when it is below the given base."""

    base_resolved = base.resolve()
    resolved = Path(candidate).resolve()
    if resolved == base_resolved or not _is_within(resolved, base_resolved):
        raise ConfigurationError(f"{label} must remain below the selected runtime root")
    return resolved


def resolve_operational_path(runtime_root: Path, value: object, label: str) -> Path:
    text_value = str(value or "")
    if not text_value:
        raise ConfigurationError(f"{label} must be a non-empty path")
    return _resolve_from_root(text_value, runtime_root.resolve())


def safe_filename_component(value: object, label: str) -> str:
    """Validate one cross-platform filename component without normalizing it."""

    text_value = str(value)
    if (
        not text_value
        or text_value in {".", ".."}
        or len(text_value) > 128
        or text_value[-1] in {" ", "."}
        or any(ord(character) < 32 for character in text_value)
        or any(
            character in WINDOWS_FORBIDDEN_FILENAME_CHARACTERS
            for character in text_value
        )
    ):
        raise ConfigurationError(f"{label} is not a safe filename component")
    return text_value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def selection_metadata(selection: ConfigSelection) -> dict[str, str | None]:
    """Return safe provenance only: no path and no configuration values."""

    return {
        "source": selection.source,
        "sha256": sha256_file(selection.path) if selection.path is not None else None,
    }
