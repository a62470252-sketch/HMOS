from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from PIL import Image

import runtime_config


ROOT = Path(__file__).resolve().parent


def load_config(path: Path | None = None) -> dict:
    selection = runtime_config.select_config(
        name="visual",
        source_root=ROOT,
        explicit=path,
        environment_name=runtime_config.VISUAL_CONFIG_ENV,
        default_name="config.base.json",
        required=True,
    )
    return runtime_config.load_json_object(selection)


def load_rgb(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGB"), dtype=np.uint8)


def load_rgb_bytes(content: bytes) -> np.ndarray:
    """Decode the exact in-memory bytes verified at the asset boundary."""

    if type(content) is not bytes or not content:
        raise ValueError("verified image payload is invalid")
    with Image.open(BytesIO(content)) as image:
        return np.array(image.convert("RGB"), dtype=np.uint8)


def save_rgb(path: Path, image: np.ndarray, quality: int = 95) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pil = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8), mode="RGB")
    if path.suffix.lower() in {".jpg", ".jpeg"}:
        pil.save(path, quality=quality, subsampling=0)
    else:
        pil.save(path)


def save_gray(path: Path, image: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image.astype(np.uint8), mode="L").save(path)


def save_masked_rgba(path: Path, image: np.ndarray, mask: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rgba = np.dstack([image, mask]).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(path)


def resize_cover(image: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    height, width = image.shape[:2]
    scale = max(target_w / width, target_h / height)
    resized_w = max(1, int(round(width * scale)))
    resized_h = max(1, int(round(height * scale)))
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
    resized = cv2.resize(image, (resized_w, resized_h), interpolation=interpolation)
    x0 = max(0, (resized_w - target_w) // 2)
    y0 = max(0, (resized_h - target_h) // 2)
    return resized[y0 : y0 + target_h, x0 : x0 + target_w]


def apply_scene_color(image: np.ndarray, cfg: dict) -> np.ndarray:
    result = image.astype(np.float32) / 255.0
    result *= float(cfg.get("blend_brightness", 0.96))
    contrast = float(cfg.get("blend_contrast", 0.98))
    result = (result - 0.5) * contrast + 0.5

    gray = np.dot(result[..., :3], np.array([0.299, 0.587, 0.114], dtype=np.float32))
    saturation = float(cfg.get("blend_saturation", 0.98))
    result = gray[..., None] * (1.0 - saturation) + result * saturation
    result[..., 0] *= float(cfg.get("blend_red", 1.015))
    result[..., 1] *= float(cfg.get("blend_green", 1.005))
    result[..., 2] *= float(cfg.get("blend_blue", 0.985))

    sigma = float(cfg.get("blend_blur_sigma", 0.35))
    mix = float(cfg.get("blend_blur_mix", 0.08))
    result = np.clip(result, 0.0, 1.0)
    if sigma > 0 and mix > 0:
        blurred = cv2.GaussianBlur(result, (0, 0), sigmaX=sigma, sigmaY=sigma)
        result = result * (1.0 - mix) + blurred * mix
    return np.clip(result * 255.0, 0, 255).astype(np.uint8)


def apply_canvas_texture(image: np.ndarray, cfg: dict) -> np.ndarray:
    """Apply a subtle deterministic weave to the continuous print surface."""
    strength = float(cfg.get("canvas_texture_strength", 0.02))
    if strength <= 0:
        return image

    height, width = image.shape[:2]
    period_x = max(3.0, float(cfg.get("canvas_texture_period_x", 8.0)))
    period_y = max(3.0, float(cfg.get("canvas_texture_period_y", 9.0)))
    noise_mix = float(cfg.get("canvas_texture_noise_mix", 0.22))
    seed = int(cfg.get("canvas_texture_seed", 1406))

    y_grid, x_grid = np.indices((height, width), dtype=np.float32)
    weave = np.sin((2.0 * np.pi / period_x) * x_grid) * np.sin(
        (2.0 * np.pi / period_y) * y_grid
    )
    cross_threads = 0.35 * np.sin((2.0 * np.pi / (period_x * 2.0)) * x_grid + 0.7)
    cross_threads *= np.cos((2.0 * np.pi / (period_y * 2.0)) * y_grid - 0.4)

    random = np.random.default_rng(seed).normal(0.0, 1.0, (height, width)).astype(np.float32)
    random = cv2.GaussianBlur(random, (0, 0), sigmaX=0.55, sigmaY=0.55)
    random /= max(1e-6, float(random.std()))

    pattern = (1.0 - noise_mix) * (weave + cross_threads) + noise_mix * random
    pattern /= max(1e-6, float(np.max(np.abs(pattern))))
    factor = 1.0 + strength * pattern
    textured = image.astype(np.float32) * factor[..., None]
    return np.clip(textured, 0, 255).astype(np.uint8)


def extract_artwork_accent(artwork: np.ndarray, cfg: dict) -> np.ndarray:
    """Return a stable accent colour representative of the artwork."""
    sample = cv2.resize(artwork, (96, 96), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(sample, cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(np.float32)
    hue, saturation, value = hsv[:, 0], hsv[:, 1], hsv[:, 2]
    valid = (
        (saturation >= float(cfg.get("palette_min_art_saturation", 35)))
        & (value >= 35)
        & (value <= 245)
    )

    if int(np.count_nonzero(valid)) < 64:
        median = np.median(sample.reshape(-1, 3), axis=0)
        return np.clip(median, 0, 255).astype(np.uint8)

    valid_hue = hue[valid]
    valid_saturation = saturation[valid]
    valid_value = value[valid]
    weights = np.power(valid_saturation / 255.0, 1.35)
    weights *= 0.35 + 0.65 * (valid_value / 255.0)

    bin_count = 24
    bin_width = 180.0 / bin_count
    bin_index = np.floor(valid_hue / bin_width).astype(np.int32) % bin_count
    histogram = np.bincount(bin_index, weights=weights, minlength=bin_count).astype(np.float32)
    smoothed = histogram + 0.45 * np.roll(histogram, 1) + 0.45 * np.roll(histogram, -1)
    peak = int(np.argmax(smoothed))
    peak_center = (peak + 0.5) * bin_width
    hue_distance = np.abs((valid_hue - peak_center + 90.0) % 180.0 - 90.0)
    cluster = hue_distance <= bin_width * 1.5
    if int(np.count_nonzero(cluster)) >= 32:
        valid_hue = valid_hue[cluster]
        valid_saturation = valid_saturation[cluster]
        weights = weights[cluster]

    angles = valid_hue * (2.0 * np.pi / 180.0)
    mean_sin = float(np.sum(np.sin(angles) * weights))
    mean_cos = float(np.sum(np.cos(angles) * weights))
    dominant_hue = (np.arctan2(mean_sin, mean_cos) * 180.0 / (2.0 * np.pi)) % 180.0
    dominant_saturation = float(np.average(valid_saturation, weights=weights))
    accent_saturation = int(np.clip(dominant_saturation, 60, 150))
    accent_value = int(cfg.get("palette_accent_value", 210))
    accent_hsv = np.array([[[dominant_hue, accent_saturation, accent_value]]], dtype=np.uint8)
    return cv2.cvtColor(accent_hsv, cv2.COLOR_HSV2RGB)[0, 0]


def adapt_template_palette(template: np.ndarray, accent_rgb: np.ndarray, cfg: dict) -> np.ndarray:
    """Tint only bright, low-saturation scene surfaces while preserving luminance."""
    if not bool(cfg.get("adaptive_palette_enabled", True)):
        return template.copy()

    strength = float(cfg.get("palette_adaptation_strength", 0.30))
    if strength <= 0:
        return template.copy()

    hsv = cv2.cvtColor(template, cv2.COLOR_RGB2HSV).astype(np.float32)
    saturation = hsv[..., 1] / 255.0
    value = hsv[..., 2] / 255.0
    neutral_limit = max(0.05, float(cfg.get("palette_neutral_saturation_limit", 0.34)))
    minimum_value = float(cfg.get("palette_minimum_value", 0.38))
    neutral_weight = np.clip((neutral_limit - saturation) / neutral_limit, 0.0, 1.0)
    light_weight = np.clip((value - minimum_value) / max(1e-6, 1.0 - minimum_value), 0.0, 1.0)
    weight = neutral_weight * light_weight

    lab = cv2.cvtColor(template, cv2.COLOR_RGB2LAB).astype(np.float32)
    accent_lab = cv2.cvtColor(
        np.asarray(accent_rgb, dtype=np.uint8).reshape(1, 1, 3), cv2.COLOR_RGB2LAB
    )[0, 0].astype(np.float32)
    target_chroma = accent_lab[1:3] - 128.0
    max_chroma = float(cfg.get("palette_max_chroma", 18.0))
    chroma_length = float(np.linalg.norm(target_chroma))
    if chroma_length > max_chroma:
        target_chroma *= max_chroma / chroma_length

    current_chroma = lab[..., 1:3] - 128.0
    mix = np.clip(weight * strength, 0.0, 1.0)[..., None]
    lab[..., 1:3] = 128.0 + current_chroma * (1.0 - mix) + target_chroma[None, None, :] * mix
    adapted = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return adapted


def polygon_mask(size: tuple[int, int], quad: np.ndarray) -> np.ndarray:
    width, height = size
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.fillConvexPoly(mask, np.rint(quad).astype(np.int32), 255, lineType=cv2.LINE_AA)
    return mask


def warp_from_shared_texture(
    texture: np.ndarray,
    source_quad: np.ndarray,
    destination_quad: np.ndarray,
    output_size: tuple[int, int],
) -> tuple[np.ndarray, np.ndarray]:
    matrix = cv2.getPerspectiveTransform(
        source_quad.astype(np.float32), destination_quad.astype(np.float32)
    )
    warped = cv2.warpPerspective(
        texture,
        matrix,
        output_size,
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return warped, polygon_mask(output_size, destination_quad)


def composite_hard(base: np.ndarray, overlay: np.ndarray, mask: np.ndarray) -> np.ndarray:
    # Keep the exact interior pixels while using the subpixel coverage written
    # by LINE_AA on the outer contour. This removes the staircase silhouette
    # without softening the printed artwork or the physical fold.
    alpha = mask.astype(np.float32) / 255.0
    result = base.astype(np.float32) * (1.0 - alpha[..., None])
    result += overlay.astype(np.float32) * alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_canvas_cast_shadow(base: np.ndarray, object_mask: np.ndarray, cfg: dict) -> np.ndarray:
    """Ground the generated canvas on a clean wall with one restrained soft shadow."""
    opacity = float(cfg.get("canvas_shadow_opacity", 0.0))
    if opacity <= 0.0:
        return base
    offset = cfg.get("canvas_shadow_offset", [-13, 17])
    offset_x, offset_y = float(offset[0]), float(offset[1])
    height, width = object_mask.shape
    transform = np.asarray([[1.0, 0.0, offset_x], [0.0, 1.0, offset_y]], dtype=np.float32)
    shifted = cv2.warpAffine(
        object_mask,
        transform,
        (width, height),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )
    sigma = max(0.5, float(cfg.get("canvas_shadow_sigma_px", 15.0)))
    soft = cv2.GaussianBlur(shifted, (0, 0), sigmaX=sigma, sigmaY=sigma)
    alpha = (soft.astype(np.float32) / 255.0) * opacity
    color = np.asarray(cfg.get("canvas_shadow_rgb", [52, 45, 40]), dtype=np.float32)
    result = base.astype(np.float32) * (1.0 - alpha[..., None])
    result += color[None, None, :] * alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def validate_geometry(cfg: dict) -> None:
    front = np.asarray(cfg["front_quad"], dtype=np.float32)
    left = np.asarray(cfg["left_quad"], dtype=np.float32)
    if front.shape != (4, 2) or left.shape != (4, 2):
        raise ValueError("front_quad и left_quad должны содержать по четыре точки")
    if not np.array_equal(left[1], front[0]) or not np.array_equal(left[2], front[3]):
        raise ValueError("Левый торец и лицевая часть должны иметь общую линию сгиба")
    if "top_quad" in cfg:
        top = np.asarray(cfg["top_quad"], dtype=np.float32)
        if top.shape != (4, 2):
            raise ValueError("top_quad должен содержать четыре точки")
        if not np.array_equal(top[2], front[1]) or not np.array_equal(top[3], front[0]):
            raise ValueError("Верхний торец и лицевая часть должны иметь общую линию сгиба")
    if "bottom_quad" in cfg:
        bottom = np.asarray(cfg["bottom_quad"], dtype=np.float32)
        if bottom.shape != (4, 2):
            raise ValueError("bottom_quad должен содержать четыре точки")
        if not np.array_equal(bottom[0], front[3]) or not np.array_equal(bottom[1], front[2]):
            raise ValueError("Нижний торец и лицевая часть должны иметь общую линию сгиба")


def _extrapolate_right_edge(image: np.ndarray, amount: int) -> np.ndarray:
    """Continue a narrow edge with structure-aware transport and new texture.

    The visible front remains untouched. Broad colour fields and line direction
    are transported through the fold, while the high-frequency component is
    synthesized from local statistics instead of being mirrored or repeated.
    The exact source edge remains the shared fold pixel.
    """
    amount = max(0, int(amount))
    if amount == 0:
        return image
    height, width = image.shape[:2]
    if width < 4:
        return cv2.copyMakeBorder(image, 0, 0, 0, amount, cv2.BORDER_REPLICATE)

    # Source files can be far larger than the final 1200x1600 marketplace card.
    # Compute only the synthetic return at its useful render resolution, then
    # restore its requested geometry. The original front is never resampled.
    target_height = 1280
    if height > target_height:
        scale = target_height / float(height)
        reduced = cv2.resize(
            image,
            (max(4, int(round(width * scale))), target_height),
            interpolation=cv2.INTER_AREA,
        )
        reduced_amount = max(4, int(round(amount * scale)))
        reduced_extended = _extrapolate_right_edge(reduced, reduced_amount)
        reduced_side = reduced_extended[:, -reduced_amount:, :]
        restored_side = cv2.resize(
            reduced_side,
            (amount, height),
            interpolation=cv2.INTER_LANCZOS4,
        )
        return np.concatenate([image, restored_side], axis=1)

    source = image.astype(np.float32)
    band_depth = max(10, min(width - 1, max(24, amount * 3)))
    source_band = source[:, -band_depth:, :]
    sigma = float(np.clip(width * 0.0028, 1.6, 3.6))
    band = cv2.GaussianBlur(source_band, (0, 0), sigmaX=sigma, sigmaY=sigma)

    # Estimate how structures cross the fold. For I(x, y) = f(y - m*x),
    # m = -Ix/Iy. A regularized, vertically smoothed field avoids unstable
    # shifts in flat regions while retaining diagonal stems and colour borders.
    gradient_x = cv2.Sobel(band, cv2.CV_32F, 1, 0, ksize=3) * 0.125
    gradient_y = cv2.Sobel(band, cv2.CV_32F, 0, 1, ksize=3) * 0.125
    direction_weights = np.square(np.linspace(0.18, 1.0, band_depth, dtype=np.float32))
    weighted_x = gradient_x * direction_weights[None, :, None]
    weighted_y = gradient_y * direction_weights[None, :, None]
    # Use the full RGB structure tensor. Gold/teal and similar colour borders
    # can have close luminance, so a luma-only estimate misses their curvature
    # and turns a cut motif into a horizontal band on the physical return.
    numerator = np.sum(weighted_x * gradient_y, axis=(1, 2)) / float(np.sum(direction_weights) * 3.0)
    denominator = np.sum(weighted_y * gradient_y, axis=(1, 2)) / float(np.sum(direction_weights) * 3.0)
    regularizer = max(1.0, float(np.percentile(denominator, 58)) * 0.32)
    direction = -numerator / (denominator + regularizer)
    direction = np.clip(direction, -0.78, 0.78).astype(np.float32)
    smooth_radius = max(2, int(round(height * 0.0025)))
    smooth_kernel = smooth_radius * 2 + 1
    direction = cv2.GaussianBlur(
        direction[:, None],
        (1, smooth_kernel),
        sigmaX=0.0,
        sigmaY=max(0.8, smooth_radius * 0.5),
        borderType=cv2.BORDER_REFLECT_101,
    )[:, 0]

    # Remove the transported component from the horizontal gradient and keep a
    # damped colour trend. This prevents dark edge slopes from collapsing into
    # a black strip while still continuing broad tonal movement.
    normal_gradient = gradient_x + direction[:, None, None] * gradient_y
    weights = np.linspace(0.35, 1.0, band_depth, dtype=np.float32)
    slope = np.sum(normal_gradient * weights[None, :, None], axis=1) / float(np.sum(weights))
    slope = cv2.GaussianBlur(
        slope[:, None, :],
        (1, smooth_kernel),
        sigmaX=0.0,
        sigmaY=max(0.8, smooth_radius * 0.5),
        borderType=cv2.BORDER_REFLECT_101,
    )[:, 0, :]
    local_range = np.ptp(band, axis=1)
    slope_limit = np.maximum(0.22, local_range * 0.022)
    slope = np.minimum(np.maximum(slope, -slope_limit), slope_limit)

    edge_profile = band[:, -1:, :]
    rows = np.arange(height, dtype=np.float32)
    steps = np.arange(1, amount + 1, dtype=np.float32)
    damping_distance = max(2.0, amount * 0.78)
    progression = damping_distance * (1.0 - np.exp(-steps / damping_distance))
    map_y = np.clip(
        rows[:, None] - direction[:, None] * progression[None, :],
        0.0,
        float(height - 1),
    ).astype(np.float32)
    transported = cv2.remap(
        edge_profile,
        np.zeros((height, amount), dtype=np.float32),
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    extension_low = transported + slope[:, None, :] * progression[None, :, None]

    local_min = np.min(band, axis=1)[:, None, :]
    local_max = np.max(band, axis=1)[:, None, :]
    guard = np.maximum(8.0, (local_max - local_min) * 0.12)
    extension_low = np.minimum(np.maximum(extension_low, local_min - guard), local_max + guard)

    # Preserve printable mid-frequency contours instead of reducing the return
    # to a low-frequency colour smear. Only the fold profile is transported;
    # it bends with the structure field and fades with depth, so no source strip
    # is mirrored, tiled or pasted onto the side.
    fine_sigma = float(np.clip(width * 0.0009, 0.72, 1.15))
    fine = cv2.GaussianBlur(source_band, (0, 0), sigmaX=fine_sigma, sigmaY=fine_sigma)
    middle = fine - band
    middle_edge = middle[:, -1:, :]
    transported_middle = cv2.remap(
        middle_edge,
        np.zeros((height, amount), dtype=np.float32),
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    middle_fade = np.linspace(0.98, 0.46, amount, dtype=np.float32)
    extension_structured = extension_low + transported_middle * middle_fade[None, :, None]

    # Retain exact-edge sharpness for the first few physical pixels, then hand
    # over to a deterministic synthetic print texture. Its amplitude comes
    # from a *wide* source band, while spatial detail is newly generated.
    # The result keeps real line/brush sharpness but cannot reproduce a flower,
    # face or other recognisable object from the front.
    high_band = source_band - fine
    high_edge = high_band[:, -1:, :]
    transported_high = cv2.remap(
        high_edge,
        np.zeros((height, amount), dtype=np.float32),
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    seam_detail = np.exp(-steps / max(1.6, amount * 0.13)).astype(np.float32)
    detail_band = source_band - band
    texture_scale = np.sqrt(np.mean(np.square(detail_band), axis=1))
    texture_scale = cv2.GaussianBlur(
        texture_scale[:, None, :],
        (1, smooth_kernel),
        sigmaX=0.0,
        sigmaY=max(0.8, smooth_radius * 0.5),
        borderType=cv2.BORDER_REFLECT_101,
    )[:, 0, :]
    edge_signature = np.asarray(image[:, -min(width, 7):, :], dtype=np.uint64)
    seed = int(np.sum(edge_signature * np.uint64(2654435761), dtype=np.uint64) & np.uint64(0xFFFFFFFF))
    random = np.random.default_rng(seed)

    # Fast 2-D multiscale synthesis supplies crisp print/brush frequencies in
    # both directions. Shared luminance texture keeps RGB edges coherent, while
    # a smaller chroma component avoids a grey/noisy appearance. No source
    # patch is copied, so recognisable edge objects cannot be duplicated.
    noise_shape = (height, amount)
    shared = random.standard_normal(noise_shape).astype(np.float32)
    chroma = random.standard_normal((height, amount, 3)).astype(np.float32)

    def multiscale(field: np.ndarray) -> np.ndarray:
        soft = cv2.GaussianBlur(field, (0, 0), sigmaX=0.82, sigmaY=0.82)
        broad = cv2.GaussianBlur(field, (0, 0), sigmaX=2.15, sigmaY=2.15)
        return 0.58 * (field - soft) + 0.72 * (soft - broad) + 0.30 * broad

    shared_texture = multiscale(shared)[:, :, None]
    chroma_texture = multiscale(chroma)
    generated_detail = 0.74 * shared_texture + 0.38 * chroma_texture

    generated_rms = np.sqrt(np.mean(np.square(generated_detail), axis=0, keepdims=True))
    generated_detail /= np.maximum(generated_rms, 1e-4)
    global_scale = np.maximum(np.median(texture_scale, axis=0, keepdims=True), 1.0)
    local_modulation = np.clip(texture_scale / global_scale, 0.45, 1.85)
    generated_detail *= global_scale[:, None, :] * local_modulation[:, None, :]
    attenuation = np.linspace(0.74, 0.52, amount, dtype=np.float32)
    generated_detail *= attenuation[None, :, None]
    extension = (
        extension_structured
        + transported_high * seam_detail[None, :, None]
        + generated_detail * (1.0 - 0.72 * seam_detail[None, :, None])
    )
    return np.concatenate([image, np.clip(extension, 0, 255).astype(np.uint8)], axis=1)


def _quilt_right_edge(image: np.ndarray, amount: int) -> np.ndarray:
    """Synthesize a sharp, non-mirrored continuation from compatible patches.

    Patches are selected from a wide border band by matching their leading
    overlap against pixels already present at the fold. The source front is
    never cropped or resampled, and no single edge row is stretched.
    """
    amount = max(0, int(amount))
    if amount == 0:
        return image
    height, width = image.shape[:2]
    if height < 12 or width < 12:
        return _extrapolate_right_edge(image, amount)

    target_height = 1120
    if height > target_height:
        scale = target_height / float(height)
        reduced = cv2.resize(
            image,
            (max(12, int(round(width * scale))), target_height),
            interpolation=cv2.INTER_AREA,
        )
        reduced_amount = max(4, int(round(amount * scale)))
        reduced_extended = _quilt_right_edge(reduced, reduced_amount)
        reduced_side = reduced_extended[:, -reduced_amount:, :]
        restored_side = cv2.resize(
            reduced_side,
            (amount, height),
            interpolation=cv2.INTER_LANCZOS4,
        )
        return np.concatenate([image, restored_side], axis=1)

    work = image.astype(np.float32)
    border_width = min(width, max(72, amount * 5))
    band = work[:, -border_width:, :]
    patch_size = int(np.clip(round(amount * 0.42), 9, 17))
    if patch_size % 2 == 0:
        patch_size += 1
    patch_size = min(patch_size, height, border_width)
    overlap = max(3, patch_size // 3)
    step = max(2, patch_size - overlap)

    canvas = np.zeros((height, border_width + amount, 3), dtype=np.float32)
    canvas[:, :border_width, :] = band
    filled = np.zeros((height, border_width + amount), dtype=bool)
    filled[:, :border_width] = True

    signature = np.asarray(image[:, -min(width, 11):, :], dtype=np.uint64)
    seed = int(np.sum(signature * np.uint64(2246822519), dtype=np.uint64) & np.uint64(0xFFFFFFFF))
    random = np.random.default_rng(seed)
    candidate_count = 72
    max_source_x = max(0, border_width - patch_size)
    max_source_y = max(0, height - patch_size)

    x_starts = list(range(border_width - overlap, border_width + amount, step))
    y_starts = list(range(0, max(1, height - patch_size + 1), step))
    if not y_starts or y_starts[-1] != max_source_y:
        y_starts.append(max_source_y)

    for x0 in x_starts:
        patch_w = min(patch_size, border_width + amount - x0)
        if patch_w <= overlap:
            continue
        for y0 in y_starts:
            patch_h = min(patch_size, height - y0)
            if patch_h < 3:
                continue
            target = canvas[y0:y0 + patch_h, x0:x0 + patch_w, :]
            known = filled[y0:y0 + patch_h, x0:x0 + patch_w]
            if not np.any(known):
                continue

            local_radius = max(patch_size * 3, int(round(height * 0.035)))
            source_y = np.clip(
                y0 + random.integers(-local_radius, local_radius + 1, size=candidate_count),
                0,
                max_source_y,
            )
            source_x = random.integers(0, max_source_x + 1, size=candidate_count)
            # Always include the closest spatial candidates; random candidates
            # add texture diversity without copying a complete edge object.
            anchors = np.array([0, max_source_x // 3, (2 * max_source_x) // 3, max_source_x])
            source_x[: len(anchors)] = anchors
            source_y[: len(anchors)] = min(y0, max_source_y)

            candidates = np.stack(
                [
                    band[sy:sy + patch_h, sx:sx + patch_w, :]
                    for sy, sx in zip(source_y, source_x)
                ],
                axis=0,
            )
            difference = candidates - target[None, :, :, :]
            known3 = known[None, :, :, None]
            denominator = max(1.0, float(np.count_nonzero(known)) * 3.0)
            scores = np.sum(np.square(difference) * known3, axis=(1, 2, 3)) / denominator

            # Prefer a patch that remains near the same vertical location and
            # whose colour statistics agree with the fold neighbourhood.
            scores += 0.015 * np.square((source_y - min(y0, max_source_y)) / max(1, patch_size))
            best = candidates[int(np.argmin(scores))]

            region = canvas[y0:y0 + patch_h, x0:x0 + patch_w, :]
            region_filled = filled[y0:y0 + patch_h, x0:x0 + patch_w]
            extension_columns = np.arange(x0, x0 + patch_w) >= border_width
            writable = np.broadcast_to(extension_columns[None, :], (patch_h, patch_w))
            new_pixels = writable & ~region_filled
            region[new_pixels] = best[new_pixels]

            existing = writable & region_filled
            if np.any(existing):
                horizontal = np.linspace(0.18, 0.82, patch_w, dtype=np.float32)[None, :]
                vertical = np.linspace(0.20, 0.80, patch_h, dtype=np.float32)[:, None]
                alpha = np.minimum(horizontal, vertical)
                alpha_values = alpha[existing][:, None]
                region[existing] = (
                    region[existing] * (1.0 - alpha_values)
                    + best[existing] * alpha_values
                )
            filled[y0:y0 + patch_h, x0:x0 + patch_w] |= writable

    side = canvas[:, border_width:border_width + amount, :]
    # Constrain the fold itself, then transition into the first synthesized
    # patch over two pixels to remove JPEG-level colour discontinuities.
    edge = work[:, -1:, :]
    blend_width = min(3, amount)
    for column in range(blend_width):
        alpha = (column + 1) / float(blend_width + 1)
        side[:, column:column + 1, :] = edge * (1.0 - alpha) + side[:, column:column + 1, :] * alpha
    return np.concatenate([image, np.clip(side, 0, 255).astype(np.uint8)], axis=1)


def extend_artwork_bleed(
    image: np.ndarray,
    *,
    left: int = 0,
    right: int = 0,
    top: int = 0,
    bottom: int = 0,
) -> np.ndarray:
    """Create fast, deterministic wrap bleed while preserving the full front."""
    result = image
    if left > 0:
        result = np.flip(_quilt_right_edge(np.flip(result, axis=1), left), axis=1).copy()
    if right > 0:
        result = _quilt_right_edge(result, right)
    if top > 0:
        transposed = np.transpose(result, (1, 0, 2))
        transposed = np.flip(_quilt_right_edge(np.flip(transposed, axis=1), top), axis=1).copy()
        result = np.transpose(transposed, (1, 0, 2)).copy()
    if bottom > 0:
        transposed = np.transpose(result, (1, 0, 2))
        transposed = _quilt_right_edge(transposed, bottom)
        result = np.transpose(transposed, (1, 0, 2)).copy()
    return result


def sharpen_source_return(image: np.ndarray, cfg: dict) -> np.ndarray:
    """Preserve source-strip detail after it is compressed onto a narrow return."""
    strength = max(0.0, float(cfg.get("wrap_source_return_sharpen_strength", 0.48)))
    if strength <= 0.0:
        return image
    sigma = max(0.25, float(cfg.get("wrap_source_return_sharpen_sigma", 0.62)))
    floating = image.astype(np.float32)
    blurred = cv2.GaussianBlur(floating, (0, 0), sigmaX=sigma, sigmaY=sigma)
    return np.clip(floating + strength * (floating - blurred), 0, 255).astype(np.uint8)


def prepare_shared_texture(art_path: Path, cfg: dict) -> tuple[np.ndarray, int, int, np.ndarray]:
    front_w = int(cfg["working_front_width_px"])
    physical_w = float(cfg["physical_front_width"])
    thickness = float(cfg["wrap_thickness"])
    side_w = max(2, int(round(front_w * thickness / physical_w)))

    artwork = load_rgb(art_path)
    source_ratio = artwork.shape[1] / artwork.shape[0]
    expected_ratio = float(cfg.get("expected_input_ratio", physical_w / float(cfg["physical_front_height"])))
    tolerance = float(cfg.get("ratio_warning_tolerance", 0.02))
    if abs(source_ratio - expected_ratio) > tolerance:
        print(
            f"Предупреждение: {art_path.name} имеет пропорцию {source_ratio:.4f}; "
            f"ожидается около {expected_ratio:.4f}. Изображение не будет обрезано или растянуто."
        )

    accent_rgb = extract_artwork_accent(artwork, cfg)
    interpolation = cv2.INTER_AREA if front_w < artwork.shape[1] else cv2.INTER_CUBIC
    wrap_mode = str(cfg.get("wrap_mode", "extrapolated_gallery_wrap")).strip().casefold()
    if wrap_mode == "extrapolated_gallery_wrap":
        front_h = max(1, int(round(front_w / source_ratio)))
        front = cv2.resize(artwork, (front_w, front_h), interpolation=interpolation)
        texture = extend_artwork_bleed(front, left=side_w)
        return texture, side_w, 0, accent_rgb
    if wrap_mode in {"true_gallery_wrap", "source_bleed_gallery_wrap", "full_face_source_wrap"}:
        # Partition the original into the same fixed four-sided UV atlas used
        # by project_generator. Even though Hero exposes only the left return,
        # reserving all four strips keeps its front identical to every slide.
        source_h, source_w = artwork.shape[:2]
        bleed_fraction = float(cfg.get("wrap_bleed_fraction", 0.028))
        bleed_fraction = float(np.clip(bleed_fraction, 0.002, 0.12))
        max_x = source_w - 1
        max_y = source_h - 1
        front_x0 = max(2, min(source_w // 4, int(round(max_x * bleed_fraction))))
        front_x1 = min(
            source_w - 3,
            max(front_x0 + 2, int(round(max_x * (1.0 - bleed_fraction)))),
        )
        front_y0 = max(2, min(source_h // 4, int(round(max_y * bleed_fraction))))
        front_y1 = min(
            source_h - 3,
            max(front_y0 + 2, int(round(max_y * (1.0 - bleed_fraction)))),
        )
        if wrap_mode == "full_face_source_wrap":
            # The complete supplied artwork stays on the face. Returns use
            # narrow, real boundary zones from that same source in their
            # original order. This deliberately avoids mirror, edge-repeat and
            # generated continuation while keeping the full composition.
            front_crop = artwork
            side_crop = artwork[:, : front_x0 + 1]
            top_crop = artwork[: front_y0 + 1, :]
            bottom_crop = artwork[front_y1:, :]
        else:
            front_crop = artwork[front_y0 : front_y1 + 1, front_x0 : front_x1 + 1]
            side_crop = artwork[front_y0 : front_y1 + 1, : front_x0 + 1]
            top_crop = artwork[: front_y0 + 1, front_x0 : front_x1 + 1]
            bottom_crop = artwork[front_y1:, front_x0 : front_x1 + 1]
        front_h = max(1, int(round(front_w / source_ratio)))
        front = cv2.resize(front_crop, (front_w, front_h), interpolation=interpolation)
        physical_h = float(cfg["physical_front_height"])
        side_h = max(2, int(round(front_h * thickness / max(1e-6, physical_h))))
        side_interpolation = cv2.INTER_AREA if side_w < side_crop.shape[1] else cv2.INTER_CUBIC
        horizontal_interpolation = (
            cv2.INTER_AREA if side_h < max(top_crop.shape[0], bottom_crop.shape[0]) else cv2.INTER_CUBIC
        )
        side = cv2.resize(side_crop, (side_w, front_h), interpolation=side_interpolation)
        top = cv2.resize(top_crop, (front_w, side_h), interpolation=horizontal_interpolation)
        bottom = cv2.resize(bottom_crop, (front_w, side_h), interpolation=horizontal_interpolation)
        side = sharpen_source_return(side, cfg)
        top = sharpen_source_return(top, cfg)
        bottom = sharpen_source_return(bottom, cfg)
        # Resampling the two regions independently may otherwise introduce a
        # one-level JPEG seam. Force the shared fold column to be identical.
        side[:, -1, :] = front[:, 0, :]
        top[-1, :, :] = front[0, :, :]
        bottom[0, :, :] = front[-1, :, :]

        # One compact atlas contains the face and all four real source returns.
        # The corner blocks are never sampled; filling them prevents undefined
        # border colours if a perspective kernel touches a neighbouring pixel.
        texture = np.empty((front_h + 2 * side_h, front_w + side_w, 3), dtype=np.uint8)
        texture[:side_h, :side_w, :] = top[:, :1, :]
        texture[:side_h, side_w:, :] = top
        texture[side_h : side_h + front_h, :side_w, :] = side
        texture[side_h : side_h + front_h, side_w:, :] = front
        texture[side_h + front_h :, :side_w, :] = bottom[:, :1, :]
        texture[side_h + front_h :, side_w:, :] = bottom
        return texture, side_w, side_h, accent_rgb
    else:
        # Legacy modes remain readable for old custom configurations.
        front_h = max(1, int(round(front_w / source_ratio)))
        front = cv2.resize(artwork, (front_w, front_h), interpolation=interpolation)
    if wrap_mode == "edge_extend":
        side = np.repeat(front[:, :1, :], side_w, axis=1)
    elif wrap_mode == "mirror":
        # Additive mirror bleed: the full front remains untouched. Reverse only
        # the narrow border strip so its last column is the exact fold pixel.
        source_width = max(1, min(front.shape[1], side_w))
        side = np.flip(front[:, :source_width, :], axis=1).copy()
        if side.shape[1] != side_w:
            side = cv2.resize(side, (side_w, front_h), interpolation=cv2.INTER_LANCZOS4)
        side[:, -1, :] = front[:, 0, :]
    elif wrap_mode not in {
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "full_face_source_wrap",
        "extrapolated_gallery_wrap",
    }:
        raise ValueError(f"Unsupported wrap_mode: {wrap_mode}")
    texture = np.concatenate([side, front], axis=1)
    return texture, side_w, 0, accent_rgb


def shade_left_region(texture: np.ndarray, fold_x: int, cfg: dict) -> np.ndarray:
    shaded = texture.astype(np.float32).copy()
    outer = float(cfg.get("left_shading_outer", 0.82))
    seam = float(cfg.get("left_shading_seam", 1.0))
    if bool(cfg.get("continuous_wrap_seam", True)):
        # Source pixels remain continuous, while the return receives its own
        # plane lighting immediately at the fold. This prevents a correctly
        # wrapped print from reading as one flat image.
        position = np.linspace(0.0, 1.0, fold_x + 1, dtype=np.float32)
        gamma = max(1.0, float(cfg.get("wrap_shading_gamma", 2.15)))
        seam_luminance = float(cfg.get("wrap_side_seam_luminance", 0.86))
        factors = outer + (seam_luminance - outer) * np.power(position, gamma)
        factors[-1] = seam_luminance
    else:
        factors = np.linspace(outer, seam, fold_x + 1, dtype=np.float32)
    shaded[:, : fold_x + 1, :] *= factors[None, :, None]
    if str(cfg.get("wrap_mode", "extrapolated_gallery_wrap")).strip().casefold() == "extrapolated_gallery_wrap":
        side = shaded[:, : fold_x + 1, :]
        seam = side[:, -1:, :].copy()
        sigma = max(0.35, float(cfg.get("wrap_return_sharpen_sigma", 0.58)))
        strength = max(0.0, float(cfg.get("wrap_return_sharpen_strength", 1.05)))
        blurred = cv2.GaussianBlur(side, (0, 0), sigmaX=sigma, sigmaY=sigma)
        side[:] = np.clip(side + strength * (side - blurred), 0, 255)
        side[:, -1:, :] = seam
    return np.clip(shaded, 0, 255).astype(np.uint8)


def shade_horizontal_regions(texture: np.ndarray, fold_y: int, cfg: dict) -> np.ndarray:
    """Shade real top/bottom returns while keeping both fold rows continuous."""
    if fold_y <= 0:
        return texture
    shaded = texture.astype(np.float32).copy()
    outer = float(cfg.get("horizontal_shading_outer", 0.72))
    seam_luminance = float(
        cfg.get(
            "wrap_horizontal_seam_luminance",
            cfg.get("wrap_side_seam_luminance", 0.86),
        )
    )
    gamma = max(1.0, float(cfg.get("wrap_shading_gamma", 2.15)))
    top_position = np.linspace(0.0, 1.0, fold_y, dtype=np.float32)
    top_factors = outer + (seam_luminance - outer) * np.power(top_position, gamma)
    bottom_factors = top_factors[::-1]
    top_factors[-1] = seam_luminance
    bottom_factors[0] = seam_luminance
    shaded[:fold_y, :, :] *= top_factors[:, None, None]
    shaded[-fold_y:, :, :] *= bottom_factors[:, None, None]
    return np.clip(shaded, 0, 255).astype(np.uint8)


def apply_fold_edge_shadow(
    image: np.ndarray,
    mask: np.ndarray,
    seam_start: np.ndarray,
    seam_end: np.ndarray,
    cfg: dict,
) -> np.ndarray:
    """Add a narrow, soft shadow on the side face next to the physical fold."""
    strength = float(cfg.get("edge_shadow_strength", 0.10))
    sigma = max(0.25, float(cfg.get("edge_shadow_sigma_px", 0.85)))
    if strength <= 0:
        return image

    y_grid, x_grid = np.indices(mask.shape, dtype=np.float32)
    x1, y1 = seam_start.astype(np.float32)
    x2, y2 = seam_end.astype(np.float32)
    dx = x2 - x1
    dy = y2 - y1
    line_length = max(1e-6, float(np.hypot(dx, dy)))
    distance = np.abs(dy * x_grid - dx * y_grid + x2 * y1 - y2 * x1) / line_length
    shadow = strength * np.exp(-0.5 * np.square(distance / sigma))
    factor = np.where(mask > 0, 1.0 - shadow, 1.0).astype(np.float32)
    result = image.astype(np.float32) * factor[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_front_scene_light(texture: np.ndarray, fold_x: int, cfg: dict) -> np.ndarray:
    """Match the artwork to sunlight coming from the right side of the room."""
    result = texture.astype(np.float32).copy()
    front_width = result.shape[1] - fold_x
    if front_width <= 1:
        return texture

    left_level = float(cfg.get("front_light_left", 0.97))
    right_level = float(cfg.get("front_light_right", 1.025))
    warmth = float(cfg.get("front_light_warmth", 0.012))
    position = np.linspace(0.0, 1.0, front_width, dtype=np.float32)
    brightness = np.linspace(left_level, right_level, front_width, dtype=np.float32)
    front = result[:, fold_x:, :]
    front *= brightness[None, :, None]
    front[..., 0] *= 1.0 + warmth * position[None, :]
    front[..., 1] *= 1.0 + warmth * 0.35 * position[None, :]
    front[..., 2] *= 1.0 - warmth * 0.55 * position[None, :]
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_bevel_highlight(
    image: np.ndarray,
    mask: np.ndarray,
    front_quad: np.ndarray,
    cfg: dict,
) -> np.ndarray:
    """Add a restrained warm highlight to the top and right bevels."""
    strength = float(cfg.get("bevel_highlight_strength", 0.075))
    if strength <= 0:
        return image

    line_mask = np.zeros(mask.shape, dtype=np.uint8)
    points = np.rint(front_quad).astype(np.int32)
    thickness = max(1, int(cfg.get("bevel_highlight_width_px", 1)))
    cv2.line(line_mask, tuple(points[0]), tuple(points[1]), 255, thickness, lineType=cv2.LINE_AA)
    cv2.line(line_mask, tuple(points[1]), tuple(points[2]), 255, thickness, lineType=cv2.LINE_AA)
    sigma = float(cfg.get("bevel_highlight_sigma_px", 0.45))
    if sigma > 0:
        line_mask = cv2.GaussianBlur(line_mask, (0, 0), sigmaX=sigma, sigmaY=sigma)

    color = np.asarray(cfg.get("bevel_highlight_rgb", [255, 238, 205]), dtype=np.float32)
    alpha = (line_mask.astype(np.float32) / 255.0) * strength
    alpha *= (mask > 0).astype(np.float32)
    result = image.astype(np.float32) * (1.0 - alpha[..., None]) + color[None, None, :] * alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def render_canvas(
    texture: np.ndarray,
    fold_x: int,
    fold_y: int,
    canvas_size: tuple[int, int],
    cfg: dict,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    height, width = texture.shape[:2]
    front_quad = np.asarray(cfg["front_quad"], dtype=np.float32)
    left_quad = np.asarray(cfg["left_quad"], dtype=np.float32)

    shared_top = float(fold_y)
    shared_bottom = float(height - fold_y - 1)
    left_source = np.array(
        [[0.0, shared_top], [fold_x, shared_top], [fold_x, shared_bottom], [0.0, shared_bottom]],
        dtype=np.float32,
    )
    front_source = np.array(
        [
            [fold_x, shared_top],
            [width - 1.0, shared_top],
            [width - 1.0, shared_bottom],
            [fold_x, shared_bottom],
        ],
        dtype=np.float32,
    )

    shaded_texture = shade_horizontal_regions(shade_left_region(texture, fold_x, cfg), fold_y, cfg)
    front_texture = texture
    left_warp, left_mask = warp_from_shared_texture(
        shaded_texture, left_source, left_quad, canvas_size
    )
    edge_cfg = dict(cfg)
    if bool(cfg.get("continuous_wrap_seam", True)):
        edge_cfg["edge_shadow_strength"] = float(cfg.get("edge_shadow_strength", 0.10)) * float(
            cfg.get("wrap_seam_shadow_scale", 0.58)
        )
    left_warp = apply_fold_edge_shadow(
        left_warp, left_mask, left_quad[1], left_quad[2], edge_cfg
    )
    returns_warp = left_warp
    returns_mask = left_mask
    if fold_y > 0 and "top_quad" in cfg:
        top_quad = np.asarray(cfg["top_quad"], dtype=np.float32)
        top_source = np.array(
            [[fold_x, 0], [width - 1, 0], [width - 1, fold_y - 1], [fold_x, fold_y - 1]],
            dtype=np.float32,
        )
        top_warp, top_mask = warp_from_shared_texture(
            shaded_texture, top_source, top_quad, canvas_size
        )
        top_warp = apply_fold_edge_shadow(
            top_warp, top_mask, top_quad[3], top_quad[2], edge_cfg
        )
        returns_warp = composite_hard(returns_warp, top_warp, top_mask)
        returns_mask = np.maximum(returns_mask, top_mask)
    if fold_y > 0 and "bottom_quad" in cfg:
        bottom_quad = np.asarray(cfg["bottom_quad"], dtype=np.float32)
        bottom_source = np.array(
            [
                [fold_x, height - fold_y],
                [width - 1, height - fold_y],
                [width - 1, height - 1],
                [fold_x, height - 1],
            ],
            dtype=np.float32,
        )
        bottom_warp, bottom_mask = warp_from_shared_texture(
            shaded_texture, bottom_source, bottom_quad, canvas_size
        )
        bottom_warp = apply_fold_edge_shadow(
            bottom_warp, bottom_mask, bottom_quad[0], bottom_quad[1], edge_cfg
        )
        returns_warp = composite_hard(returns_warp, bottom_warp, bottom_mask)
        returns_mask = np.maximum(returns_mask, bottom_mask)
    front_warp, front_mask = warp_from_shared_texture(
        front_texture, front_source, front_quad, canvas_size
    )
    front_warp = apply_bevel_highlight(front_warp, front_mask, front_quad, cfg)
    return front_warp, returns_warp, front_mask, returns_mask


def save_static_masks(
    cfg: dict, canvas_size: tuple[int, int], target_dir: Path
) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    front = polygon_mask(canvas_size, np.asarray(cfg["front_quad"], dtype=np.float32))
    left = polygon_mask(canvas_size, np.asarray(cfg["left_quad"], dtype=np.float32))
    save_gray(target_dir / "front_mask.png", front)
    save_gray(target_dir / "left_side_mask.png", left)


def seam_crop(image: np.ndarray, cfg: dict, margin: int = 30, scale: int = 4) -> np.ndarray:
    seam = np.array([cfg["front_quad"][0], cfg["front_quad"][3]], dtype=np.int32)
    x0 = max(0, int(seam[:, 0].min()) - margin)
    x1 = min(image.shape[1], int(seam[:, 0].max()) + margin + 1)
    y0 = max(0, int(seam[:, 1].min()) - 8)
    y1 = min(image.shape[0], int(seam[:, 1].max()) + 9)
    crop = image[y0:y1, x0:x1]
    return cv2.resize(crop, (crop.shape[1] * scale, crop.shape[0] * scale), interpolation=cv2.INTER_NEAREST)


def process_one(
    template: np.ndarray,
    art_path: Path,
    out_path: Path,
    cfg: dict,
    debug: bool,
    debug_root: Path | None = None,
) -> None:
    canvas_h, canvas_w = template.shape[:2]
    texture, fold_x, fold_y, accent_rgb = prepare_shared_texture(art_path, cfg)
    adapted_template = adapt_template_palette(template, accent_rgb, cfg)
    front_warp, left_warp, front_mask, left_mask = render_canvas(
        texture, fold_x, fold_y, (canvas_w, canvas_h), cfg
    )

    object_mask = np.maximum(front_mask, left_mask)
    grounded_template = apply_canvas_cast_shadow(adapted_template, object_mask, cfg)
    composed = composite_hard(grounded_template, left_warp, left_mask)
    composed = composite_hard(composed, front_warp, front_mask)
    save_rgb(out_path, composed, quality=int(cfg.get("jpeg_quality", 96)))

    if debug:
        debug_dir = (debug_root or (ROOT / ".runtime" / "debug")) / art_path.stem
        save_masked_rgba(debug_dir / "front_warp.png", front_warp, front_mask)
        save_masked_rgba(debug_dir / "left_warp.png", left_warp, left_mask)
        save_gray(debug_dir / "front_mask.png", front_mask)
        save_gray(debug_dir / "left_mask.png", left_mask)
        swatch = np.full((120, 360, 3), accent_rgb, dtype=np.uint8)
        save_rgb(debug_dir / "palette_swatch.png", swatch)
        save_rgb(debug_dir / "seam_zoom.png", seam_crop(composed, cfg))
        save_rgb(debug_dir / "final_overlay.png", composed)


def make_uv_grid(width: int, height: int, fold_x: int) -> np.ndarray:
    grid = np.full((height, width, 3), 232, dtype=np.uint8)
    for x in range(0, width, 80):
        color = (30, 130, 220) if x != fold_x else (220, 30, 30)
        cv2.line(grid, (x, 0), (x, height - 1), color, 3)
    for y in range(0, height, 80):
        cv2.line(grid, (0, y), (width - 1, y), (40, 170, 80), 2)
    cv2.line(grid, (fold_x, 0), (fold_x, height - 1), (230, 20, 20), 5)
    return grid


def save_geometry_test(template: np.ndarray, cfg: dict, debug_root: Path) -> None:
    front_w = int(cfg["working_front_width_px"])
    front_h = int(cfg["working_front_height_px"])
    side_w = max(2, int(round(front_w * float(cfg["wrap_thickness"]) / float(cfg["physical_front_width"]))))
    grid = make_uv_grid(front_w + side_w, front_h, side_w)
    canvas_h, canvas_w = template.shape[:2]
    front_warp, left_warp, front_mask, left_mask = render_canvas(
        grid, side_w, 0, (canvas_w, canvas_h), cfg
    )
    result = composite_hard(template, left_warp, left_mask)
    result = composite_hard(result, front_warp, front_mask)
    target = debug_root / "_geometry"
    save_rgb(target / "uv_grid.png", result)
    save_rgb(target / "seam_zoom.png", seam_crop(result, cfg))


def allowed_files(folder: Path, extensions: Iterable[str]) -> list[Path]:
    accepted = {extension.lower() for extension in extensions}
    return sorted(path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in accepted)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HOLSTORY Hero UV generator")
    parser.add_argument(
        "--visual-config",
        type=Path,
        help="Reviewed visual JSON; overrides HOLSTORY_VISUAL_CONFIG",
    )
    parser.add_argument(
        "--runtime-root",
        type=Path,
        help="Local input/output/state root; overrides HOLSTORY_RUNTIME_ROOT",
    )
    parser.add_argument("--input-dir", type=Path, help="Input path relative to runtime root")
    parser.add_argument("--output-dir", type=Path, help="Output path relative to runtime root")
    parser.add_argument(
        "--validate-config-only",
        action="store_true",
        help="Validate visual configuration and exit without creating files",
    )
    parser.add_argument("--debug", action="store_true", help="сохранить маски, слои и увеличенный стык")
    parser.add_argument("--limit", type=int, default=0, help="обработать только первые N файлов")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    runtime_config.enforce_stabilization_execution_lock(
        validate_config_only=args.validate_config_only
    )
    runtime_root, runtime_source = runtime_config.select_runtime_root(
        source_root=ROOT,
        explicit=args.runtime_root,
    )
    cfg = load_config(args.visual_config)
    try:
        validate_geometry(cfg)
    except Exception:
        raise runtime_config.ConfigurationError(
            "visual configuration failed geometry validation"
        ) from None

    template_path = runtime_config.resolve_contained_child(
        ROOT,
        cfg["template_path"],
        "template_path",
    )
    if args.validate_config_only:
        if not template_path.is_file():
            raise runtime_config.ConfigurationError(
                "configured visual template was not found"
            )
        print(f"Visual configuration validation PASS (runtime={runtime_source}).")
        return
    if not template_path.exists():
        raise FileNotFoundError(f"Не найден шаблон: {template_path}")
    template = load_rgb(template_path)
    canvas_h, canvas_w = template.shape[:2]
    debug_root = runtime_root / "debug"
    save_static_masks(cfg, (canvas_w, canvas_h), runtime_root / "generated_masks")

    input_dir = runtime_config.resolve_contained_child(
        runtime_root,
        args.input_dir or "input",
        "input_dir",
    )
    output_dir = runtime_config.resolve_contained_child(
        runtime_root,
        args.output_dir or "output",
        "output_dir",
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    files = allowed_files(input_dir, cfg["extensions"])
    if args.limit > 0:
        files = files[: args.limit]
    if not files:
        print("Папка input пуста. Добавьте изображения и запустите программу снова.")
        return

    if args.debug:
        save_geometry_test(template, cfg, debug_root)

    for art_path in files:
        out_path = output_dir / f"{art_path.stem}{cfg['output_suffix']}.jpg"
        process_one(template, art_path, out_path, cfg, args.debug, debug_root)
        print(f"Готово: {out_path.name}")


if __name__ == "__main__":
    raise SystemExit(runtime_config.run_cli_safely(main))
