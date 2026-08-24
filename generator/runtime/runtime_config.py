from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping


VISUAL_CONFIG_ENV = "HOLSTORY_VISUAL_CONFIG"
PROJECT_CONFIG_ENV = "HOLSTORY_PROJECT_CONFIG"
PROJECT_OVERLAY_ENV = "HOLSTORY_PROJECT_OVERLAY"
PRODUCT_DATA_ENV = "HOLSTORY_PRODUCT_DATA"
RUNTIME_ROOT_ENV = "HOLSTORY_RUNTIME_ROOT"
GENERATION_LIFECYCLE = "BLOCKED_PENDING_REVIEWED_GEOMETRY_RENDER_HANDOFF"

ONE_LOCAL_PREVIEW_SCHEMA = "hmos.generator.one-local-preview-authorization.v7"
ONE_LOCAL_PREVIEW_STATUS = "CONSUMED_BEFORE_RENDER"
ONE_LOCAL_PREVIEW_ATTEMPT = 7
ONE_LOCAL_PREVIEW_ARTWORK_ID = "1042"
ONE_LOCAL_PREVIEW_SIZE_CM = (28, 35)
ONE_LOCAL_PREVIEW_MODE = "preview"
ONE_LOCAL_PREVIEW_OUTPUT_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06-28x35",
    "07",
    "08",
    "09",
    "10",
    "11",
)
ONE_LOCAL_PREVIEW_SHARED_SOURCE_SHA256 = (
    "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"
)
ONE_LOCAL_PREVIEW_DECISION_SHA256 = (
    "107facc8c0fb5e9febcd2abe4299452fc389f1d0f018f710268c253a5384767f"
)
ONE_LOCAL_PREVIEW_PRODUCT_DATA_SHA256 = (
    "fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705"
)
ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256 = (
    "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"
)
ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256 = (
    "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8"
)
ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
ONE_LOCAL_PREVIEW_SOURCE_PREPARATION_SHA256 = (
    "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"
)
ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL_SHA256 = (
    "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d"
)
ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION_SHA256 = (
    "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db"
)
ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION_SHA256 = (
    "f815c211f05e8a2b8dcf2fe50cb5fb6f577220dc26fb7f9a78b6c2d0300bd872"
)
ONE_LOCAL_PREVIEW_APPROVED_REGISTRY_SHA256 = (
    "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"
)
_RUNTIME_DIRECTORY = Path(__file__).resolve().parent
_REPOSITORY_ROOT = _RUNTIME_DIRECTORY.parents[1]
_NATIVE_PATH_TYPE = type(Path())
ONE_LOCAL_PREVIEW_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "one-local-preview-1042-28x35-r7"
)
ONE_LOCAL_PREVIEW_MARKER = ONE_LOCAL_PREVIEW_RUNTIME_ROOT / "authorization_state.json"
ONE_LOCAL_PREVIEW_DECISION = (
    _REPOSITORY_ROOT
    / "decisions"
    / "2026-08-23-artwork-1042-mobile-hero-correction-and-local-preview.md"
)
ONE_LOCAL_PREVIEW_PROJECT_BASE = _RUNTIME_DIRECTORY / "project.base.json"
ONE_LOCAL_PREVIEW_PROJECT_GENERATOR = (
    _REPOSITORY_ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "preview_7_historical_bindings"
    / "RECONSTRUCTED_BYTE_IDENTICAL_project_generator_36433c77ec70.py"
)
ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE = (
    _RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_size_slide_activation_v1.json"
)
ONE_LOCAL_PREVIEW_SOURCE_PREPARATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "all_15_local_source_preparation_receipt_v2.json"
)
ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_marketplace_copy_approval_v1.json"
)
ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_marketplace_copy_application_v1.json"
)
ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_mobile_hero_correction_application_v1.json"
)
ONE_LOCAL_PREVIEW_APPROVED_REGISTRY = (
    _REPOSITORY_ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "registry_create_remaining_14"
    / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx"
)
ONE_LOCAL_PREVIEW_PRODUCT_DATA = _RUNTIME_DIRECTORY / "product_data.local.json"
ONE_LOCAL_PREVIEW_PROJECT_OVERLAY = (
    ONE_LOCAL_PREVIEW_RUNTIME_ROOT / "project.local.json"
)
ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(ONE_LOCAL_PREVIEW_PROJECT_OVERLAY),
    "--product-data",
    str(ONE_LOCAL_PREVIEW_PRODUCT_DATA),
    "--runtime-root",
    str(ONE_LOCAL_PREVIEW_RUNTIME_ROOT),
    "--mode",
    ONE_LOCAL_PREVIEW_MODE,
    "--slides",
    ",".join(ONE_LOCAL_PREVIEW_OUTPUT_IDS),
    "--artworks",
    ONE_LOCAL_PREVIEW_ARTWORK_ID,
)
_ONE_LOCAL_PREVIEW_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_one_local_preview_context",
    default=None,
)
_ONE_LOCAL_PREVIEW_CAPABILITY = object()

CONTROLLED_STAGE_1_SCHEMA = "hmos.generator.controlled-stage-1-authorization.v1"
CONTROLLED_STAGE_1_STATUS = "CONSUMED_BEFORE_RENDER"
CONTROLLED_STAGE_1_ARTWORK_ID = "1042"
CONTROLLED_STAGE_1_MODE = "preview"
CONTROLLED_STAGE_1_OUTPUT_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06-28x35",
    "06-35x44",
    "06-44x55",
    "06-55x70",
    "06-80x100",
    "06-100x120",
    "07",
    "08",
    "09",
    "10",
    "11",
)
CONTROLLED_STAGE_1_SHARED_SOURCE_SHA256 = (
    "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"
)
CONTROLLED_STAGE_1_DECISION_SHA256 = (
    "550cd8f065f37bb34e2083097528b79dfd8651faab749a465dfb2e15bff464cf"
)
CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256 = (
    "93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd"
)
CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
CONTROLLED_STAGE_1_PROJECT_BASE_SHA256 = (
    "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"
)
CONTROLLED_STAGE_1_PROJECT_GENERATOR_SHA256 = (
    "f8169eb86a3048d29c1a45bef119244d9424f12f21924cca5956c062ecb17293"
)
CONTROLLED_STAGE_1_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
CONTROLLED_STAGE_1_SLIDE06_ACTIVATION_SHA256 = (
    "f3195cf51571682ed562cddb7856c9c6734b0c4c33daa68639af1e1c7911a2bb"
)
CONTROLLED_STAGE_1_SOURCE_PREPARATION_SHA256 = (
    "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
)
CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY_SHA256 = (
    "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"
)
CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
CONTROLLED_STAGE_1_READINESS_SHA256 = (
    "021f75dbca1c0908ff9d9ec5f166be99fe9d376cdb7c07e8ff18c2600059f83b"
)
CONTROLLED_STAGE_1_APPROVED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
CONTROLLED_STAGE_1_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-1-1042-v1"
)
CONTROLLED_STAGE_1_MARKER = (
    CONTROLLED_STAGE_1_RUNTIME_ROOT / "authorization_state.json"
)
CONTROLLED_STAGE_1_DECISION = (
    _REPOSITORY_ROOT
    / "decisions"
    / "2026-08-23-artwork-1042-controlled-stage-1.md"
)
CONTROLLED_STAGE_1_PROJECT_BASE = _RUNTIME_DIRECTORY / "project.base.json"
CONTROLLED_STAGE_1_PROJECT_GENERATOR = _RUNTIME_DIRECTORY / "project_generator.py"
CONTROLLED_STAGE_1_EXECUTOR = _RUNTIME_DIRECTORY / "controlled_stage_1_1042.py"
CONTROLLED_STAGE_1_SLIDE06_TEMPLATE = (
    _RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
CONTROLLED_STAGE_1_SLIDE06_ACTIVATION = (
    _REPOSITORY_ROOT / "pipeline" / "artwork_1042_size_slide_activation_v1.json"
)
CONTROLLED_STAGE_1_SOURCE_PREPARATION = (
    _REPOSITORY_ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v3.json"
)
CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY = (
    _REPOSITORY_ROOT / "pipeline" / "all_15_source_use_authority_v2.json"
)
CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "remaining_14_registry_to_stage_binding_result_v1.json"
)
CONTROLLED_STAGE_1_READINESS = (
    _REPOSITORY_ROOT / "pipeline" / "controlled_1_5_15_readiness_v13.json"
)
CONTROLLED_STAGE_1_APPROVED_REGISTRY = (
    _REPOSITORY_ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HMOS_Product_Master_Registry_v1.1.xlsx"
)
CONTROLLED_STAGE_1_PRODUCT_DATA = _RUNTIME_DIRECTORY / "product_data.local.json"
CONTROLLED_STAGE_1_PROJECT_OVERLAY = (
    CONTROLLED_STAGE_1_RUNTIME_ROOT / "project.local.json"
)
CONTROLLED_STAGE_1_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(CONTROLLED_STAGE_1_PROJECT_OVERLAY),
    "--product-data",
    str(CONTROLLED_STAGE_1_PRODUCT_DATA),
    "--runtime-root",
    str(CONTROLLED_STAGE_1_RUNTIME_ROOT),
    "--mode",
    CONTROLLED_STAGE_1_MODE,
    "--slides",
    ",".join(CONTROLLED_STAGE_1_OUTPUT_IDS),
    "--artworks",
    CONTROLLED_STAGE_1_ARTWORK_ID,
)
_CONTROLLED_STAGE_1_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_controlled_stage_1_context",
    default=None,
)
_CONTROLLED_STAGE_1_CAPABILITY = object()

CONTROLLED_STAGE_5_SCHEMA = "hmos.generator.controlled-stage-5-authorization.v1"
CONTROLLED_STAGE_5_STATUS = "CONSUMED_BEFORE_RENDER"
CONTROLLED_STAGE_5_STAGE = "PROFILE_PREP_5"
CONTROLLED_STAGE_5_ARTWORK_IDS = ("1048", "1042", "1047", "1050", "1043")
CONTROLLED_STAGE_5_MODE = "preview"
CONTROLLED_STAGE_5_OUTPUT_IDS = CONTROLLED_STAGE_1_OUTPUT_IDS
CONTROLLED_STAGE_5_MEDIA_MASTER_OUTPUT_COUNT = 80
CONTROLLED_STAGE_5_SHARED_SOURCE_SHA256_BY_ARTWORK = (
    ("1048", "09750a525fd463a568e1a9bceaa0c6e4f012676d51dac4264c67d94142b7e35e"),
    ("1042", "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"),
    ("1047", "105777b2f0309f93e6abd6218d7b893616f12c93c3dc7b617e7f79bba3d075fc"),
    ("1050", "d8f4a4ea4437593fe4d1091ce601aff8a6659d2e09f4bb6e050911787cc71c75"),
    ("1043", "dcdb4338d97dab0a2a48650f3412cafde969dbede473b0788d0e552ed7ebea64"),
)
CONTROLLED_STAGE_5_DECISION_SHA256 = (
    "74dddfcc51e87ec0136a21600ba03001b19bdc4f99952f285ce810a9e8897b1b"
)
CONTROLLED_STAGE_5_SOURCE_STAGE_SHA256 = CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256
CONTROLLED_STAGE_5_PRODUCT_DATA_SHA256 = CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256
CONTROLLED_STAGE_5_PROJECT_BASE_SHA256 = CONTROLLED_STAGE_1_PROJECT_BASE_SHA256
CONTROLLED_STAGE_5_PROJECT_GENERATOR_SHA256 = (
    "2657997602274fa054f7ff1ba3f0a7c71efe28a983e349104aa442b938586903"
)
CONTROLLED_STAGE_5_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
CONTROLLED_STAGE_5_SOURCE_PREPARATION_SHA256 = (
    "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
)
CONTROLLED_STAGE_5_SOURCE_USE_AUTHORITY_SHA256 = (
    "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"
)
CONTROLLED_STAGE_5_REGISTRY_STAGE_BINDING_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
CONTROLLED_STAGE_5_STAGE_PROJECTION_SHA256 = (
    "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18"
)
CONTROLLED_STAGE_5_STAGE_PROJECTION_DIGEST = (
    "7e142f31ca65c3d6ef9c9123ff90bc976a48364e767739895607c5b040357319"
)
CONTROLLED_STAGE_5_SELLER_ARTICLE_APPROVAL_SHA256 = (
    "a73f43afce1d8ec6ccffbb18c91707bb30fd9175216964f0e15271bef832e0b0"
)
CONTROLLED_STAGE_5_APPROVED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
CONTROLLED_STAGE_5_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-5-urban-v1"
)
CONTROLLED_STAGE_5_MARKER = (
    CONTROLLED_STAGE_5_RUNTIME_ROOT / "authorization_state.json"
)
CONTROLLED_STAGE_5_DECISION = (
    _REPOSITORY_ROOT
    / "decisions"
    / "2026-08-23-profile-prep-5-controlled-execution.md"
)
CONTROLLED_STAGE_5_PROJECT_BASE = _RUNTIME_DIRECTORY / "project.base.json"
CONTROLLED_STAGE_5_PROJECT_GENERATOR = _RUNTIME_DIRECTORY / "project_generator.py"
CONTROLLED_STAGE_5_EXECUTOR = _RUNTIME_DIRECTORY / "controlled_stage_5.py"
CONTROLLED_STAGE_5_SLIDE06_TEMPLATE = CONTROLLED_STAGE_1_SLIDE06_TEMPLATE
CONTROLLED_STAGE_5_SOURCE_PREPARATION = CONTROLLED_STAGE_1_SOURCE_PREPARATION
CONTROLLED_STAGE_5_SOURCE_USE_AUTHORITY = CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY
CONTROLLED_STAGE_5_REGISTRY_STAGE_BINDING = CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING
CONTROLLED_STAGE_5_STAGE_PROJECTION = (
    _REPOSITORY_ROOT / "pipeline" / "all_15_batch_stage_projection_v4.json"
)
CONTROLLED_STAGE_5_SELLER_ARTICLE_APPROVAL = (
    _REPOSITORY_ROOT / "pipeline" / "profile_prep_5_seller_articles_approval_v1.json"
)
CONTROLLED_STAGE_5_APPROVED_REGISTRY = CONTROLLED_STAGE_1_APPROVED_REGISTRY
CONTROLLED_STAGE_5_PRODUCT_DATA = _RUNTIME_DIRECTORY / "product_data.local.json"
CONTROLLED_STAGE_5_PROJECT_OVERLAY = (
    CONTROLLED_STAGE_5_RUNTIME_ROOT / "project.local.json"
)
CONTROLLED_STAGE_5_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(CONTROLLED_STAGE_5_PROJECT_OVERLAY),
    "--product-data",
    str(CONTROLLED_STAGE_5_PRODUCT_DATA),
    "--runtime-root",
    str(CONTROLLED_STAGE_5_RUNTIME_ROOT),
    "--mode",
    CONTROLLED_STAGE_5_MODE,
    "--slides",
    ",".join(CONTROLLED_STAGE_5_OUTPUT_IDS),
    "--artworks",
    ",".join(CONTROLLED_STAGE_5_ARTWORK_IDS),
)
_CONTROLLED_STAGE_5_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_controlled_stage_5_context",
    default=None,
)
_CONTROLLED_STAGE_5_CAPABILITY = object()

CONTROLLED_STAGE_15_SCHEMA = "hmos.generator.controlled-stage-15-authorization.v1"
CONTROLLED_STAGE_15_STATUS = "CONSUMED_BEFORE_RENDER"
CONTROLLED_STAGE_15_STAGE = "MATRIX_PREP_15"
CONTROLLED_STAGE_15_ARTWORK_IDS = (
    "518", "510", "525", "512", "966", "1101", "2008", "1136",
    "396", "598", "1048", "1042", "1047", "1050", "1043",
)
CONTROLLED_STAGE_15_MODE = "preview"
CONTROLLED_STAGE_15_OUTPUT_IDS = CONTROLLED_STAGE_1_OUTPUT_IDS
CONTROLLED_STAGE_15_MEDIA_MASTER_OUTPUT_COUNT = 240
CONTROLLED_STAGE_15_SHARED_SOURCE_SHA256_BY_ARTWORK = (
    ("518", "b7c6d21b16f53a88ea2ebf02490abd262cc6127a7dd5bf2e1fe87a8b2da43fca"),
    ("510", "96a75d894f071a61feb9da4e6553e2965fd511e56827ac7099b94057b437cc36"),
    ("525", "5cb282b211d40505b6c1b249db58409d38c23d72aedc04f4e57ea94f7aa3f523"),
    ("512", "36d0c70a485632761d262d004753898e6645bbac4a0080a9310bf41124930385"),
    ("966", "c12fdab3026f3eb3858945713b4c0271939a13e8bb2aa95157d6dddb52cfca89"),
    ("1101", "81adf89b9d684b20d72af9ed195a7d239967b4503d949257db244748bac8e6b4"),
    ("2008", "93ad18a3111848aab8a82fb767dd3ac7a873a8bdf3a520063d7f12fe35badb4e"),
    ("1136", "72d1516e94203d42c4c62ab733424a13c44850d74df6ef102de543f41f06b74a"),
    ("396", "6b69adbf5f0e8776f75baf55e194be2db27bcc76c4310f3a15d87f272bd99bee"),
    ("598", "f5ffe7b78876cf925c417128da7d7dd0255071c35670c7a47043f5ad5a11da36"),
    ("1048", "09750a525fd463a568e1a9bceaa0c6e4f012676d51dac4264c67d94142b7e35e"),
    ("1042", "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"),
    ("1047", "105777b2f0309f93e6abd6218d7b893616f12c93c3dc7b617e7f79bba3d075fc"),
    ("1050", "d8f4a4ea4437593fe4d1091ce601aff8a6659d2e09f4bb6e050911787cc71c75"),
    ("1043", "dcdb4338d97dab0a2a48650f3412cafde969dbede473b0788d0e552ed7ebea64"),
)
CONTROLLED_STAGE_15_DECISION_SHA256 = (
    "fbf32189ae26d5188236f79e2434bde63b653982a284aecd65b75b1b4cb05f62"
)
CONTROLLED_STAGE_15_REQUEST_SHA256 = (
    "cc92c623c7a60257a9f593eea9bdb4fa9026b4a4e96b1f319a6ba01f6d6efc83"
)
CONTROLLED_STAGE_15_READINESS_SHA256 = (
    "7a0a86ec2360ae43677b7450826e75edaf392045580ff3ed1b291515af98bf51"
)
CONTROLLED_STAGE_15_SOURCE_STAGE_SHA256 = CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256
CONTROLLED_STAGE_15_PRODUCT_DATA_SHA256 = CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256
CONTROLLED_STAGE_15_PROJECT_BASE_SHA256 = CONTROLLED_STAGE_1_PROJECT_BASE_SHA256
CONTROLLED_STAGE_15_PROJECT_GENERATOR_SHA256 = (
    "b76229b1618a7cfd159d18d9b90c2839309a59afe6ddaa90b0df2a2a8a133c44"
)
CONTROLLED_STAGE_15_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
CONTROLLED_STAGE_15_SOURCE_PREPARATION_SHA256 = (
    "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
)
CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY_SHA256 = (
    "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"
)
CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
CONTROLLED_STAGE_15_STAGE_PROJECTION_SHA256 = (
    "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18"
)
CONTROLLED_STAGE_15_BATCH_PREFLIGHT_SHA256 = (
    "df9f153a38037a32ea70627a91679f7027632617fd23765a876a4f6f58b7ec09"
)
CONTROLLED_STAGE_15_STAGE_PROJECTION_DIGEST = (
    "e90a57d9a97c549d782ce38efd7ff2cc0cfdc5acb557788cc376baac534ca384"
)
CONTROLLED_STAGE_15_CONTENT_ACTIVATION_SHA256 = (
    "9304b930ee9176f1642d4feb70ccab81a0399327276a0d8cb6c5fba9c173649f"
)
CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION_SHA256 = (
    "d83ae92da84ccc0c9e96dd4c46a09a63a057f24c2b4373272ebc1d5a7e5efa79"
)
CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION_SHA256 = (
    "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db"
)
CONTROLLED_STAGE_15_APPROVED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
CONTROLLED_STAGE_15_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-15-all-v1"
)
CONTROLLED_STAGE_15_MARKER = (
    CONTROLLED_STAGE_15_RUNTIME_ROOT / "authorization_state.json"
)
CONTROLLED_STAGE_15_DECISION = (
    _REPOSITORY_ROOT
    / "decisions"
    / "2026-08-24-matrix-prep-15-controlled-execution.md"
)
CONTROLLED_STAGE_15_REQUEST = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "matrix_prep_15_controlled_execution_request_v1.json"
)
CONTROLLED_STAGE_15_READINESS = (
    _REPOSITORY_ROOT / "pipeline" / "matrix_prep_15_execution_readiness_v2.json"
)
CONTROLLED_STAGE_15_PREEXECUTION_BINDING = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "matrix_prep_15_preexecution_binding_v1.json"
)
CONTROLLED_STAGE_15_PROJECT_BASE = _RUNTIME_DIRECTORY / "project.base.json"
CONTROLLED_STAGE_15_PROJECT_GENERATOR = _RUNTIME_DIRECTORY / "project_generator.py"
CONTROLLED_STAGE_15_EXECUTOR = _RUNTIME_DIRECTORY / "controlled_stage_15.py"
CONTROLLED_STAGE_15_SLIDE06_TEMPLATE = CONTROLLED_STAGE_1_SLIDE06_TEMPLATE
CONTROLLED_STAGE_15_SOURCE_PREPARATION = CONTROLLED_STAGE_1_SOURCE_PREPARATION
CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY = CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY
CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING = CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING
CONTROLLED_STAGE_15_STAGE_PROJECTION = CONTROLLED_STAGE_5_STAGE_PROJECTION
CONTROLLED_STAGE_15_BATCH_PREFLIGHT = (
    _REPOSITORY_ROOT / "pipeline" / "all_15_batch_source_stage_preflight_v4.json"
)
CONTROLLED_STAGE_15_CONTENT_ACTIVATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "matrix_prep_15_no_render_activation_application_v1.json"
)
CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "remaining_14_marketplace_copy_application_v1.json"
)
CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_marketplace_copy_application_v1.json"
)
CONTROLLED_STAGE_15_APPROVED_REGISTRY = CONTROLLED_STAGE_1_APPROVED_REGISTRY
CONTROLLED_STAGE_15_PRODUCT_DATA = _RUNTIME_DIRECTORY / "product_data.local.json"
CONTROLLED_STAGE_15_PROJECT_OVERLAY = (
    CONTROLLED_STAGE_15_RUNTIME_ROOT / "project.local.json"
)
CONTROLLED_STAGE_15_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(CONTROLLED_STAGE_15_PROJECT_OVERLAY),
    "--product-data",
    str(CONTROLLED_STAGE_15_PRODUCT_DATA),
    "--runtime-root",
    str(CONTROLLED_STAGE_15_RUNTIME_ROOT),
    "--mode",
    CONTROLLED_STAGE_15_MODE,
    "--slides",
    ",".join(CONTROLLED_STAGE_15_OUTPUT_IDS),
    "--artworks",
    ",".join(CONTROLLED_STAGE_15_ARTWORK_IDS),
)
_CONTROLLED_STAGE_15_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_controlled_stage_15_context",
    default=None,
)
_CONTROLLED_STAGE_15_CAPABILITY = object()

LOCAL_RELEASE_CANDIDATE_15_SCHEMA = (
    "hmos.generator.local-release-candidate-15-v3-fresh-completion-authorization.v1"
)
LOCAL_RELEASE_CANDIDATE_15_STATUS = "CONSUMED_BEFORE_RENDER"
LOCAL_RELEASE_CANDIDATE_15_STAGE = CONTROLLED_STAGE_15_STAGE
LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS = CONTROLLED_STAGE_15_ARTWORK_IDS
LOCAL_RELEASE_CANDIDATE_15_MODE = "preview"
LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS = CONTROLLED_STAGE_15_OUTPUT_IDS
LOCAL_RELEASE_CANDIDATE_15_MEDIA_MASTER_OUTPUT_COUNT = 240
LOCAL_RELEASE_CANDIDATE_15_SHARED_SOURCE_SHA256_BY_ARTWORK = (
    CONTROLLED_STAGE_15_SHARED_SOURCE_SHA256_BY_ARTWORK
)
LOCAL_RELEASE_CANDIDATE_15_DECISION_SHA256 = (
    "b9625e15f4609fc7093bce16ca313841f80731c94288b6ff994ee425695104e9"
)
LOCAL_RELEASE_CANDIDATE_15_REQUEST_SHA256 = (
    "104b4d0682c44f3cbceb8d80d4779ccef4b7b2c68df7d14b9df4412179805d01"
)
LOCAL_RELEASE_CANDIDATE_15_READINESS_SHA256 = (
    "b3b6b6f781daa242312922deb320b50ccf46cbb889ba63ed4bd556df1c74359c"
)
LOCAL_RELEASE_CANDIDATE_15_RECOVERY_APPROVAL_SHA256 = (
    "c7124b6dd262a1b621dc29f6695c9bbc067f38dedb32a54aee126b060b37279e"
)
LOCAL_RELEASE_CANDIDATE_15_FAILED_ATTEMPT_SHA256 = (
    "031e026a5f8f1819c7b734a2f885cbfef901cc0e5d6b7bc8fbeaa8740d98e1f2"
)
LOCAL_RELEASE_CANDIDATE_15_FIRST_FAILED_ATTEMPT_SHA256 = (
    "9e2450e711dd60b0aec8fb57a299d67122437e264fd28f5a3aa38243457a9f63"
)
LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V1_MARKER_SHA256 = (
    "c2c240e8d0a0edfbd872a91cb7f8ca4dc43fbb78ded97af5467125691a616b54"
)
LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V2_MARKER_SHA256 = (
    "1c30749d9b4c432cdce8837d513eca88145b88fd2e2dcc9dff493884adce4551"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RESULT_SHA256 = (
    "ce46cedc8791b8a9baf5b6baae756d2c273670827941bffe691334f61989908a"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_VISUAL_QA_SHA256 = (
    "2f46c8683e448731e88eff3b5b50b040a0aaec43e0fb94adf2e722ae96c6af28"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RECEIPT_SHA256 = (
    "65f7f63fb949a684206c8aaec2490660f019220ac7b0db0d2c2d2f36732e17fc"
)
LOCAL_RELEASE_CANDIDATE_15_SOURCE_STAGE_SHA256 = (
    CONTROLLED_STAGE_15_SOURCE_STAGE_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA_SHA256 = (
    CONTROLLED_STAGE_15_PRODUCT_DATA_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_PROJECT_BASE_SHA256 = (
    CONTROLLED_STAGE_15_PROJECT_BASE_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_PROJECT_GENERATOR_SHA256 = (
    "9fa7050ef2e18a9e7d4c066873da323e3c1f90940b92fbd7082a50da65a29b4d"
)
LOCAL_RELEASE_CANDIDATE_15_SLIDE06_TEMPLATE_SHA256 = (
    CONTROLLED_STAGE_15_SLIDE06_TEMPLATE_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_SOURCE_PREPARATION_SHA256 = (
    CONTROLLED_STAGE_15_SOURCE_PREPARATION_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_SOURCE_USE_AUTHORITY_SHA256 = (
    CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_REGISTRY_STAGE_BINDING_SHA256 = (
    CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION_SHA256 = (
    CONTROLLED_STAGE_15_STAGE_PROJECTION_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_BATCH_PREFLIGHT_SHA256 = (
    CONTROLLED_STAGE_15_BATCH_PREFLIGHT_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION_DIGEST = (
    CONTROLLED_STAGE_15_STAGE_PROJECTION_DIGEST
)
LOCAL_RELEASE_CANDIDATE_15_CONTENT_ACTIVATION_SHA256 = (
    CONTROLLED_STAGE_15_CONTENT_ACTIVATION_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_REMAINING_COPY_APPLICATION_SHA256 = (
    CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_ARTWORK_1042_COPY_APPLICATION_SHA256 = (
    CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_APPROVED_REGISTRY_SHA256 = (
    CONTROLLED_STAGE_15_APPROVED_REGISTRY_SHA256
)
LOCAL_RELEASE_CANDIDATE_15_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "local-release-candidate-15-v3"
)
LOCAL_RELEASE_CANDIDATE_15_MARKER = (
    LOCAL_RELEASE_CANDIDATE_15_RUNTIME_ROOT / "authorization_state.json"
)
LOCAL_RELEASE_CANDIDATE_15_DECISION = (
    _REPOSITORY_ROOT
    / "decisions"
    / "2026-08-24-local-release-candidate-15-v3-fresh-completion.md"
)
LOCAL_RELEASE_CANDIDATE_15_REQUEST = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_v3_fresh_completion_request_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_READINESS = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_v3_execution_readiness_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_RECOVERY_APPROVAL = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_v3_fresh_completion_approval_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_FAILED_ATTEMPT = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_v2_partial_attempt_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_FIRST_FAILED_ATTEMPT = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_failed_attempt_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V1_MARKER = (
    _RUNTIME_DIRECTORY
    / ".runtime"
    / "local-release-candidate-15-v1"
    / "authorization_state.json"
)
LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V2_MARKER = (
    _RUNTIME_DIRECTORY
    / ".runtime"
    / "local-release-candidate-15-v2"
    / "authorization_state.json"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RESULT = (
    _REPOSITORY_ROOT / "pipeline" / "matrix_prep_15_execution_result_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_VISUAL_QA = (
    _REPOSITORY_ROOT / "pipeline" / "matrix_prep_15_visual_qa_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RECEIPT = (
    CONTROLLED_STAGE_15_RUNTIME_ROOT / "CONTROLLED_STAGE_15_RECEIPT.json"
)
LOCAL_RELEASE_CANDIDATE_15_PREEXECUTION_BINDING = (
    _REPOSITORY_ROOT
    / "pipeline"
    / "local_release_candidate_15_v3_preexecution_binding_v1.json"
)
LOCAL_RELEASE_CANDIDATE_15_PROJECT_BASE = CONTROLLED_STAGE_15_PROJECT_BASE
LOCAL_RELEASE_CANDIDATE_15_PROJECT_GENERATOR = CONTROLLED_STAGE_15_PROJECT_GENERATOR
LOCAL_RELEASE_CANDIDATE_15_EXECUTOR = (
    _RUNTIME_DIRECTORY / "controlled_release_candidate_15.py"
)
LOCAL_RELEASE_CANDIDATE_15_SLIDE06_TEMPLATE = (
    CONTROLLED_STAGE_15_SLIDE06_TEMPLATE
)
LOCAL_RELEASE_CANDIDATE_15_SOURCE_PREPARATION = (
    CONTROLLED_STAGE_15_SOURCE_PREPARATION
)
LOCAL_RELEASE_CANDIDATE_15_SOURCE_USE_AUTHORITY = (
    CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY
)
LOCAL_RELEASE_CANDIDATE_15_REGISTRY_STAGE_BINDING = (
    CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING
)
LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION = (
    CONTROLLED_STAGE_15_STAGE_PROJECTION
)
LOCAL_RELEASE_CANDIDATE_15_BATCH_PREFLIGHT = CONTROLLED_STAGE_15_BATCH_PREFLIGHT
LOCAL_RELEASE_CANDIDATE_15_CONTENT_ACTIVATION = (
    CONTROLLED_STAGE_15_CONTENT_ACTIVATION
)
LOCAL_RELEASE_CANDIDATE_15_REMAINING_COPY_APPLICATION = (
    CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION
)
LOCAL_RELEASE_CANDIDATE_15_ARTWORK_1042_COPY_APPLICATION = (
    CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION
)
LOCAL_RELEASE_CANDIDATE_15_APPROVED_REGISTRY = (
    CONTROLLED_STAGE_15_APPROVED_REGISTRY
)
LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA = CONTROLLED_STAGE_15_PRODUCT_DATA
LOCAL_RELEASE_CANDIDATE_15_PROJECT_OVERLAY = (
    LOCAL_RELEASE_CANDIDATE_15_RUNTIME_ROOT / "project.local.json"
)
LOCAL_RELEASE_CANDIDATE_15_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(LOCAL_RELEASE_CANDIDATE_15_PROJECT_OVERLAY),
    "--product-data",
    str(LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA),
    "--runtime-root",
    str(LOCAL_RELEASE_CANDIDATE_15_RUNTIME_ROOT),
    "--mode",
    LOCAL_RELEASE_CANDIDATE_15_MODE,
    "--slides",
    ",".join(LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS),
    "--artworks",
    ",".join(LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS),
)
_LOCAL_RELEASE_CANDIDATE_15_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_local_release_candidate_15_context",
    default=None,
)
_LOCAL_RELEASE_CANDIDATE_15_CAPABILITY = object()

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


@dataclass(frozen=True)
class _OneLocalPreviewPermit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


@dataclass(frozen=True)
class _ControlledStage1Permit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


@dataclass(frozen=True)
class _ControlledStage5Permit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


@dataclass(frozen=True)
class _ControlledStage15Permit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


@dataclass(frozen=True)
class _LocalReleaseCandidate15Permit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


def one_local_preview_arguments(source_stage_index: Path) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("one local Preview source stage is invalid")
    return (
        *ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def controlled_stage_1_arguments(source_stage_index: Path) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 1 source stage is invalid")
    return (
        *CONTROLLED_STAGE_1_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def controlled_stage_5_arguments(source_stage_index: Path) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 5 source stage is invalid")
    return (
        *CONTROLLED_STAGE_5_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def controlled_stage_15_arguments(source_stage_index: Path) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 15 source stage is invalid")
    return (
        *CONTROLLED_STAGE_15_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def local_release_candidate_15_arguments(
    source_stage_index: Path,
) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("local Release Candidate source stage is invalid")
    return (
        *LOCAL_RELEASE_CANDIDATE_15_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def _is_lower_hex64(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _validate_one_local_preview_bound_files(payload: dict[str, Any]) -> None:
    expected = (
        (ONE_LOCAL_PREVIEW_PROJECT_BASE, ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256),
        (
            ONE_LOCAL_PREVIEW_PROJECT_GENERATOR,
            ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE,
            ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_SOURCE_PREPARATION,
            ONE_LOCAL_PREVIEW_SOURCE_PREPARATION_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL,
            ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION,
            ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION,
            ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_APPROVED_REGISTRY,
            ONE_LOCAL_PREVIEW_APPROVED_REGISTRY_SHA256,
        ),
    )
    for path, expected_sha256 in expected:
        try:
            resolved = path.resolve(strict=True)
            status = resolved.stat(follow_symlinks=False)
            if (
                resolved != path
                or resolved.is_symlink()
                or not stat.S_ISREG(status.st_mode)
                or getattr(status, "st_file_attributes", 0) & 0x400
                or status.st_size <= 0
            ):
                raise ConfigurationError(
                    "one local Preview corrected slide binding is invalid"
                )
            digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
        except ConfigurationError:
            raise
        except (OSError, RuntimeError, ValueError):
            raise ConfigurationError(
                "one local Preview corrected slide binding is invalid"
            ) from None
        if digest != expected_sha256:
            raise ConfigurationError(
                "one local Preview corrected slide binding changed"
            )
    try:
        product_data_sha256 = hashlib.sha256(
            ONE_LOCAL_PREVIEW_PRODUCT_DATA.read_bytes()
        ).hexdigest()
    except OSError:
        raise ConfigurationError(
            "one local Preview Product data binding is invalid"
        ) from None
    if product_data_sha256 != ONE_LOCAL_PREVIEW_PRODUCT_DATA_SHA256:
        raise ConfigurationError(
            "one local Preview Product data binding changed"
        )
    try:
        activation = ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION.resolve(strict=True)
        status = activation.stat(follow_symlinks=False)
        if (
            activation != ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION
            or activation.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
        ):
            raise ConfigurationError(
                "one local Preview corrected slide binding is invalid"
            )
        activation_sha256 = hashlib.sha256(activation.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError(
            "one local Preview corrected slide binding is invalid"
        ) from None
    if activation_sha256 != payload["slide06_activation_sha256"]:
        raise ConfigurationError(
            "one local Preview corrected slide binding changed"
        )


def _read_one_local_preview_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != ONE_LOCAL_PREVIEW_MARKER
    ):
        raise ConfigurationError("one local Preview authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError("one local Preview authorization is invalid")
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 4096
        ):
            raise ConfigurationError("one local Preview authorization is invalid")
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("one local Preview authorization is invalid") from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("one local Preview authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError("one local Preview authorization is invalid")
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError("one local Preview authorization is invalid") from None
    expected_keys = {
        "schema",
        "status",
        "attempt",
        "decision_sha256",
        "artwork_id",
        "size_cm",
        "mode",
        "selected_output_ids",
        "shared_source_sha256",
        "source_routing_status",
        "source_stage_index_sha256",
        "product_data_sha256",
        "runtime_binding_sha256",
        "project_base_sha256",
        "project_generator_sha256",
        "slide06_template_sha256",
        "slide06_activation_sha256",
        "source_preparation_receipt_sha256",
        "marketplace_copy_approval_sha256",
        "marketplace_copy_application_sha256",
        "mobile_hero_correction_application_sha256",
        "approved_registry_sha256",
        "created_at",
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != ONE_LOCAL_PREVIEW_SCHEMA
        or payload.get("status") != ONE_LOCAL_PREVIEW_STATUS
        or payload.get("attempt") != ONE_LOCAL_PREVIEW_ATTEMPT
        or payload.get("decision_sha256") != ONE_LOCAL_PREVIEW_DECISION_SHA256
        or payload.get("artwork_id") != ONE_LOCAL_PREVIEW_ARTWORK_ID
        or payload.get("size_cm") != list(ONE_LOCAL_PREVIEW_SIZE_CM)
        or payload.get("mode") != ONE_LOCAL_PREVIEW_MODE
        or payload.get("selected_output_ids")
        != list(ONE_LOCAL_PREVIEW_OUTPUT_IDS)
        or payload.get("shared_source_sha256")
        != ONE_LOCAL_PREVIEW_SHARED_SOURCE_SHA256
        or payload.get("source_routing_status")
        != "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"
        or not _is_lower_hex64(payload.get("source_stage_index_sha256"))
        or payload.get("product_data_sha256")
        != ONE_LOCAL_PREVIEW_PRODUCT_DATA_SHA256
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256
        or payload.get("slide06_template_sha256")
        != ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256
        or not _is_lower_hex64(payload.get("slide06_activation_sha256"))
        or payload.get("source_preparation_receipt_sha256")
        != ONE_LOCAL_PREVIEW_SOURCE_PREPARATION_SHA256
        or payload.get("marketplace_copy_approval_sha256")
        != ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL_SHA256
        or payload.get("marketplace_copy_application_sha256")
        != ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION_SHA256
        or payload.get("mobile_hero_correction_application_sha256")
        != ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION_SHA256
        or payload.get("approved_registry_sha256")
        != ONE_LOCAL_PREVIEW_APPROVED_REGISTRY_SHA256
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("one local Preview authorization is invalid")
    try:
        decision_digest = hashlib.sha256(
            ONE_LOCAL_PREVIEW_DECISION.read_bytes()
        ).hexdigest()
    except OSError:
        raise ConfigurationError("one local Preview decision is unavailable") from None
    if decision_digest != ONE_LOCAL_PREVIEW_DECISION_SHA256:
        raise ConfigurationError("one local Preview decision changed")
    _validate_one_local_preview_bound_files(payload)
    return payload, digest


def _validated_preview_source_stage(
    source_stage_index: Path,
    *,
    expected_sha256: str,
) -> tuple[Path, str]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE or not _is_lower_hex64(
        expected_sha256
    ):
        raise ConfigurationError("one local Preview source stage is invalid")
    try:
        resolved = source_stage_index.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != source_stage_index
            or not resolved.is_absolute()
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 1024 * 1024
        ):
            raise ConfigurationError(
                "one local Preview source stage is invalid"
            )
        digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError(
            "one local Preview source stage is invalid"
        ) from None
    if digest != expected_sha256:
        raise ConfigurationError("one local Preview source stage changed")
    return resolved, digest


def _controlled_stage_1_file_sha256(path: Path) -> str:
    try:
        resolved = path.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != path
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
        ):
            raise ConfigurationError("controlled Stage 1 binding is invalid")
        return hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 1 binding is invalid") from None


def _validate_controlled_stage_1_bound_files(payload: dict[str, Any]) -> None:
    expected = (
        (CONTROLLED_STAGE_1_PROJECT_BASE, CONTROLLED_STAGE_1_PROJECT_BASE_SHA256),
        (
            CONTROLLED_STAGE_1_PROJECT_GENERATOR,
            CONTROLLED_STAGE_1_PROJECT_GENERATOR_SHA256,
        ),
        (
            CONTROLLED_STAGE_1_SLIDE06_TEMPLATE,
            CONTROLLED_STAGE_1_SLIDE06_TEMPLATE_SHA256,
        ),
        (
            CONTROLLED_STAGE_1_SLIDE06_ACTIVATION,
            CONTROLLED_STAGE_1_SLIDE06_ACTIVATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_1_SOURCE_PREPARATION,
            CONTROLLED_STAGE_1_SOURCE_PREPARATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY,
            CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY_SHA256,
        ),
        (
            CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING,
            CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING_SHA256,
        ),
        (CONTROLLED_STAGE_1_READINESS, CONTROLLED_STAGE_1_READINESS_SHA256),
        (
            CONTROLLED_STAGE_1_APPROVED_REGISTRY,
            CONTROLLED_STAGE_1_APPROVED_REGISTRY_SHA256,
        ),
        (CONTROLLED_STAGE_1_PRODUCT_DATA, CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256),
    )
    for path, expected_sha256 in expected:
        if _controlled_stage_1_file_sha256(path) != expected_sha256:
            raise ConfigurationError("controlled Stage 1 binding changed")
    if (
        _controlled_stage_1_file_sha256(Path(__file__))
        != payload.get("runtime_config_sha256")
    ):
        raise ConfigurationError("controlled Stage 1 runtime lock changed")
    if (
        _controlled_stage_1_file_sha256(CONTROLLED_STAGE_1_EXECUTOR)
        != payload.get("executor_sha256")
    ):
        raise ConfigurationError("controlled Stage 1 executor changed")


def _read_controlled_stage_1_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != CONTROLLED_STAGE_1_MARKER
    ):
        raise ConfigurationError("controlled Stage 1 authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError("controlled Stage 1 authorization is invalid")
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 8192
        ):
            raise ConfigurationError("controlled Stage 1 authorization is invalid")
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 1 authorization is invalid") from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("controlled Stage 1 authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError("controlled Stage 1 authorization is invalid")
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError("controlled Stage 1 authorization is invalid") from None
    expected_keys = {
        "schema",
        "status",
        "decision_sha256",
        "artwork_id",
        "mode",
        "selected_output_ids",
        "shared_source_sha256",
        "source_stage_index_sha256",
        "product_data_sha256",
        "runtime_binding_sha256",
        "project_base_sha256",
        "project_generator_sha256",
        "runtime_config_sha256",
        "executor_sha256",
        "slide06_template_sha256",
        "slide06_activation_sha256",
        "source_preparation_receipt_sha256",
        "source_use_authority_sha256",
        "registry_stage_binding_sha256",
        "readiness_sha256",
        "approved_registry_sha256",
        "created_at",
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != CONTROLLED_STAGE_1_SCHEMA
        or payload.get("status") != CONTROLLED_STAGE_1_STATUS
        or payload.get("decision_sha256") != CONTROLLED_STAGE_1_DECISION_SHA256
        or payload.get("artwork_id") != CONTROLLED_STAGE_1_ARTWORK_ID
        or payload.get("mode") != CONTROLLED_STAGE_1_MODE
        or payload.get("selected_output_ids")
        != list(CONTROLLED_STAGE_1_OUTPUT_IDS)
        or payload.get("shared_source_sha256")
        != CONTROLLED_STAGE_1_SHARED_SOURCE_SHA256
        or payload.get("source_stage_index_sha256")
        != CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256
        or payload.get("product_data_sha256")
        != CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != CONTROLLED_STAGE_1_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != CONTROLLED_STAGE_1_PROJECT_GENERATOR_SHA256
        or not _is_lower_hex64(payload.get("runtime_config_sha256"))
        or not _is_lower_hex64(payload.get("executor_sha256"))
        or payload.get("slide06_template_sha256")
        != CONTROLLED_STAGE_1_SLIDE06_TEMPLATE_SHA256
        or payload.get("slide06_activation_sha256")
        != CONTROLLED_STAGE_1_SLIDE06_ACTIVATION_SHA256
        or payload.get("source_preparation_receipt_sha256")
        != CONTROLLED_STAGE_1_SOURCE_PREPARATION_SHA256
        or payload.get("source_use_authority_sha256")
        != CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY_SHA256
        or payload.get("registry_stage_binding_sha256")
        != CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING_SHA256
        or payload.get("readiness_sha256") != CONTROLLED_STAGE_1_READINESS_SHA256
        or payload.get("approved_registry_sha256")
        != CONTROLLED_STAGE_1_APPROVED_REGISTRY_SHA256
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("controlled Stage 1 authorization is invalid")
    if (
        _controlled_stage_1_file_sha256(CONTROLLED_STAGE_1_DECISION)
        != CONTROLLED_STAGE_1_DECISION_SHA256
    ):
        raise ConfigurationError("controlled Stage 1 decision changed")
    _validate_controlled_stage_1_bound_files(payload)
    return payload, digest


def _validated_controlled_stage_1_source_stage(
    source_stage_index: Path,
) -> tuple[Path, str]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 1 source stage is invalid")
    try:
        resolved = source_stage_index.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != source_stage_index
            or not resolved.is_absolute()
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 1024 * 1024
        ):
            raise ConfigurationError("controlled Stage 1 source stage is invalid")
        digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 1 source stage is invalid") from None
    if digest != CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256:
        raise ConfigurationError("controlled Stage 1 source stage changed")
    return resolved, digest


def _controlled_stage_5_file_sha256(path: Path) -> str:
    try:
        resolved = path.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != path
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
        ):
            raise ConfigurationError("controlled Stage 5 binding is invalid")
        return hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 5 binding is invalid") from None


def _validate_controlled_stage_5_bound_files(payload: dict[str, Any]) -> None:
    expected = (
        (CONTROLLED_STAGE_5_PROJECT_BASE, CONTROLLED_STAGE_5_PROJECT_BASE_SHA256),
        (
            CONTROLLED_STAGE_5_PROJECT_GENERATOR,
            CONTROLLED_STAGE_5_PROJECT_GENERATOR_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_SLIDE06_TEMPLATE,
            CONTROLLED_STAGE_5_SLIDE06_TEMPLATE_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_SOURCE_PREPARATION,
            CONTROLLED_STAGE_5_SOURCE_PREPARATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_SOURCE_USE_AUTHORITY,
            CONTROLLED_STAGE_5_SOURCE_USE_AUTHORITY_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_REGISTRY_STAGE_BINDING,
            CONTROLLED_STAGE_5_REGISTRY_STAGE_BINDING_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_STAGE_PROJECTION,
            CONTROLLED_STAGE_5_STAGE_PROJECTION_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_SELLER_ARTICLE_APPROVAL,
            CONTROLLED_STAGE_5_SELLER_ARTICLE_APPROVAL_SHA256,
        ),
        (
            CONTROLLED_STAGE_5_APPROVED_REGISTRY,
            CONTROLLED_STAGE_5_APPROVED_REGISTRY_SHA256,
        ),
        (CONTROLLED_STAGE_5_PRODUCT_DATA, CONTROLLED_STAGE_5_PRODUCT_DATA_SHA256),
    )
    for path, expected_sha256 in expected:
        if _controlled_stage_5_file_sha256(path) != expected_sha256:
            raise ConfigurationError("controlled Stage 5 binding changed")
    if (
        _controlled_stage_5_file_sha256(Path(__file__))
        != payload.get("runtime_config_sha256")
    ):
        raise ConfigurationError("controlled Stage 5 runtime lock changed")
    if (
        _controlled_stage_5_file_sha256(CONTROLLED_STAGE_5_EXECUTOR)
        != payload.get("executor_sha256")
    ):
        raise ConfigurationError("controlled Stage 5 executor changed")


def _read_controlled_stage_5_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != CONTROLLED_STAGE_5_MARKER
    ):
        raise ConfigurationError("controlled Stage 5 authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError("controlled Stage 5 authorization is invalid")
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 16384
        ):
            raise ConfigurationError("controlled Stage 5 authorization is invalid")
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 5 authorization is invalid") from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("controlled Stage 5 authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError("controlled Stage 5 authorization is invalid")
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError("controlled Stage 5 authorization is invalid") from None
    expected_keys = {
        "schema",
        "status",
        "decision_sha256",
        "stage",
        "artwork_ids",
        "mode",
        "selected_output_ids",
        "expected_media_master_output_count",
        "shared_source_sha256_by_artwork",
        "source_stage_index_sha256",
        "product_data_sha256",
        "runtime_binding_sha256",
        "project_base_sha256",
        "project_generator_sha256",
        "runtime_config_sha256",
        "executor_sha256",
        "slide06_template_sha256",
        "source_preparation_receipt_sha256",
        "source_use_authority_sha256",
        "registry_stage_binding_sha256",
        "stage_projection_sha256",
        "stage_projection_digest",
        "seller_article_approval_sha256",
        "approved_registry_sha256",
        "created_at",
    }
    expected_sources = {
        artwork_id: digest
        for artwork_id, digest in CONTROLLED_STAGE_5_SHARED_SOURCE_SHA256_BY_ARTWORK
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != CONTROLLED_STAGE_5_SCHEMA
        or payload.get("status") != CONTROLLED_STAGE_5_STATUS
        or payload.get("decision_sha256") != CONTROLLED_STAGE_5_DECISION_SHA256
        or payload.get("stage") != CONTROLLED_STAGE_5_STAGE
        or payload.get("artwork_ids") != list(CONTROLLED_STAGE_5_ARTWORK_IDS)
        or payload.get("mode") != CONTROLLED_STAGE_5_MODE
        or payload.get("selected_output_ids")
        != list(CONTROLLED_STAGE_5_OUTPUT_IDS)
        or payload.get("expected_media_master_output_count")
        != CONTROLLED_STAGE_5_MEDIA_MASTER_OUTPUT_COUNT
        or payload.get("shared_source_sha256_by_artwork") != expected_sources
        or payload.get("source_stage_index_sha256")
        != CONTROLLED_STAGE_5_SOURCE_STAGE_SHA256
        or payload.get("product_data_sha256")
        != CONTROLLED_STAGE_5_PRODUCT_DATA_SHA256
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != CONTROLLED_STAGE_5_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != CONTROLLED_STAGE_5_PROJECT_GENERATOR_SHA256
        or not _is_lower_hex64(payload.get("runtime_config_sha256"))
        or not _is_lower_hex64(payload.get("executor_sha256"))
        or payload.get("slide06_template_sha256")
        != CONTROLLED_STAGE_5_SLIDE06_TEMPLATE_SHA256
        or payload.get("source_preparation_receipt_sha256")
        != CONTROLLED_STAGE_5_SOURCE_PREPARATION_SHA256
        or payload.get("source_use_authority_sha256")
        != CONTROLLED_STAGE_5_SOURCE_USE_AUTHORITY_SHA256
        or payload.get("registry_stage_binding_sha256")
        != CONTROLLED_STAGE_5_REGISTRY_STAGE_BINDING_SHA256
        or payload.get("stage_projection_sha256")
        != CONTROLLED_STAGE_5_STAGE_PROJECTION_SHA256
        or payload.get("stage_projection_digest")
        != CONTROLLED_STAGE_5_STAGE_PROJECTION_DIGEST
        or payload.get("seller_article_approval_sha256")
        != CONTROLLED_STAGE_5_SELLER_ARTICLE_APPROVAL_SHA256
        or payload.get("approved_registry_sha256")
        != CONTROLLED_STAGE_5_APPROVED_REGISTRY_SHA256
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("controlled Stage 5 authorization is invalid")
    if (
        _controlled_stage_5_file_sha256(CONTROLLED_STAGE_5_DECISION)
        != CONTROLLED_STAGE_5_DECISION_SHA256
    ):
        raise ConfigurationError("controlled Stage 5 decision changed")
    _validate_controlled_stage_5_bound_files(payload)
    return payload, digest


def _validated_controlled_stage_5_source_stage(
    source_stage_index: Path,
) -> tuple[Path, str]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 5 source stage is invalid")
    try:
        resolved = source_stage_index.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != source_stage_index
            or not resolved.is_absolute()
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 1024 * 1024
        ):
            raise ConfigurationError("controlled Stage 5 source stage is invalid")
        digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 5 source stage is invalid") from None
    if digest != CONTROLLED_STAGE_5_SOURCE_STAGE_SHA256:
        raise ConfigurationError("controlled Stage 5 source stage changed")
    return resolved, digest


def _controlled_stage_15_file_sha256(path: Path) -> str:
    try:
        resolved = path.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != path
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
        ):
            raise ConfigurationError("controlled Stage 15 binding is invalid")
        return hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 15 binding is invalid") from None


def _validate_controlled_stage_15_bound_files(payload: dict[str, Any]) -> None:
    expected = (
        (CONTROLLED_STAGE_15_PROJECT_BASE, CONTROLLED_STAGE_15_PROJECT_BASE_SHA256),
        (
            CONTROLLED_STAGE_15_PROJECT_GENERATOR,
            CONTROLLED_STAGE_15_PROJECT_GENERATOR_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_SLIDE06_TEMPLATE,
            CONTROLLED_STAGE_15_SLIDE06_TEMPLATE_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_SOURCE_PREPARATION,
            CONTROLLED_STAGE_15_SOURCE_PREPARATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY,
            CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING,
            CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_STAGE_PROJECTION,
            CONTROLLED_STAGE_15_STAGE_PROJECTION_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_BATCH_PREFLIGHT,
            CONTROLLED_STAGE_15_BATCH_PREFLIGHT_SHA256,
        ),
        (CONTROLLED_STAGE_15_REQUEST, CONTROLLED_STAGE_15_REQUEST_SHA256),
        (CONTROLLED_STAGE_15_READINESS, CONTROLLED_STAGE_15_READINESS_SHA256),
        (
            CONTROLLED_STAGE_15_CONTENT_ACTIVATION,
            CONTROLLED_STAGE_15_CONTENT_ACTIVATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION,
            CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION,
            CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION_SHA256,
        ),
        (
            CONTROLLED_STAGE_15_APPROVED_REGISTRY,
            CONTROLLED_STAGE_15_APPROVED_REGISTRY_SHA256,
        ),
        (CONTROLLED_STAGE_15_PRODUCT_DATA, CONTROLLED_STAGE_15_PRODUCT_DATA_SHA256),
    )
    for path, expected_sha256 in expected:
        if _controlled_stage_15_file_sha256(path) != expected_sha256:
            raise ConfigurationError("controlled Stage 15 binding changed")
    if (
        _controlled_stage_15_file_sha256(CONTROLLED_STAGE_15_PREEXECUTION_BINDING)
        != payload.get("preexecution_binding_sha256")
    ):
        raise ConfigurationError("controlled Stage 15 preexecution binding changed")
    if (
        _controlled_stage_15_file_sha256(Path(__file__))
        != payload.get("runtime_config_sha256")
    ):
        raise ConfigurationError("controlled Stage 15 runtime lock changed")
    if (
        _controlled_stage_15_file_sha256(CONTROLLED_STAGE_15_EXECUTOR)
        != payload.get("executor_sha256")
    ):
        raise ConfigurationError("controlled Stage 15 executor changed")


def _read_controlled_stage_15_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != CONTROLLED_STAGE_15_MARKER
    ):
        raise ConfigurationError("controlled Stage 15 authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError("controlled Stage 15 authorization is invalid")
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 32768
        ):
            raise ConfigurationError("controlled Stage 15 authorization is invalid")
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 15 authorization is invalid") from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("controlled Stage 15 authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError("controlled Stage 15 authorization is invalid")
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError("controlled Stage 15 authorization is invalid") from None
    expected_keys = {
        "schema",
        "status",
        "decision_sha256",
        "request_sha256",
        "readiness_sha256",
        "preexecution_binding_sha256",
        "stage",
        "artwork_ids",
        "mode",
        "selected_output_ids",
        "expected_media_master_output_count",
        "shared_source_sha256_by_artwork",
        "source_stage_index_sha256",
        "product_data_sha256",
        "runtime_binding_sha256",
        "project_base_sha256",
        "project_generator_sha256",
        "runtime_config_sha256",
        "executor_sha256",
        "slide06_template_sha256",
        "source_preparation_receipt_sha256",
        "source_use_authority_sha256",
        "registry_stage_binding_sha256",
        "stage_projection_sha256",
        "stage_projection_digest",
        "batch_preflight_sha256",
        "content_activation_sha256",
        "remaining_14_copy_application_sha256",
        "artwork_1042_copy_application_sha256",
        "approved_registry_sha256",
        "created_at",
    }
    expected_sources = {
        artwork_id: digest
        for artwork_id, digest in CONTROLLED_STAGE_15_SHARED_SOURCE_SHA256_BY_ARTWORK
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != CONTROLLED_STAGE_15_SCHEMA
        or payload.get("status") != CONTROLLED_STAGE_15_STATUS
        or payload.get("decision_sha256") != CONTROLLED_STAGE_15_DECISION_SHA256
        or payload.get("request_sha256") != CONTROLLED_STAGE_15_REQUEST_SHA256
        or payload.get("readiness_sha256") != CONTROLLED_STAGE_15_READINESS_SHA256
        or not _is_lower_hex64(payload.get("preexecution_binding_sha256"))
        or payload.get("stage") != CONTROLLED_STAGE_15_STAGE
        or payload.get("artwork_ids") != list(CONTROLLED_STAGE_15_ARTWORK_IDS)
        or payload.get("mode") != CONTROLLED_STAGE_15_MODE
        or payload.get("selected_output_ids")
        != list(CONTROLLED_STAGE_15_OUTPUT_IDS)
        or payload.get("expected_media_master_output_count")
        != CONTROLLED_STAGE_15_MEDIA_MASTER_OUTPUT_COUNT
        or payload.get("shared_source_sha256_by_artwork") != expected_sources
        or payload.get("source_stage_index_sha256")
        != CONTROLLED_STAGE_15_SOURCE_STAGE_SHA256
        or payload.get("product_data_sha256")
        != CONTROLLED_STAGE_15_PRODUCT_DATA_SHA256
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != CONTROLLED_STAGE_15_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != CONTROLLED_STAGE_15_PROJECT_GENERATOR_SHA256
        or not _is_lower_hex64(payload.get("runtime_config_sha256"))
        or not _is_lower_hex64(payload.get("executor_sha256"))
        or payload.get("slide06_template_sha256")
        != CONTROLLED_STAGE_15_SLIDE06_TEMPLATE_SHA256
        or payload.get("source_preparation_receipt_sha256")
        != CONTROLLED_STAGE_15_SOURCE_PREPARATION_SHA256
        or payload.get("source_use_authority_sha256")
        != CONTROLLED_STAGE_15_SOURCE_USE_AUTHORITY_SHA256
        or payload.get("registry_stage_binding_sha256")
        != CONTROLLED_STAGE_15_REGISTRY_STAGE_BINDING_SHA256
        or payload.get("stage_projection_sha256")
        != CONTROLLED_STAGE_15_STAGE_PROJECTION_SHA256
        or payload.get("stage_projection_digest")
        != CONTROLLED_STAGE_15_STAGE_PROJECTION_DIGEST
        or payload.get("batch_preflight_sha256")
        != CONTROLLED_STAGE_15_BATCH_PREFLIGHT_SHA256
        or payload.get("content_activation_sha256")
        != CONTROLLED_STAGE_15_CONTENT_ACTIVATION_SHA256
        or payload.get("remaining_14_copy_application_sha256")
        != CONTROLLED_STAGE_15_REMAINING_COPY_APPLICATION_SHA256
        or payload.get("artwork_1042_copy_application_sha256")
        != CONTROLLED_STAGE_15_ARTWORK_1042_COPY_APPLICATION_SHA256
        or payload.get("approved_registry_sha256")
        != CONTROLLED_STAGE_15_APPROVED_REGISTRY_SHA256
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("controlled Stage 15 authorization is invalid")
    if (
        _controlled_stage_15_file_sha256(CONTROLLED_STAGE_15_DECISION)
        != CONTROLLED_STAGE_15_DECISION_SHA256
    ):
        raise ConfigurationError("controlled Stage 15 decision changed")
    _validate_controlled_stage_15_bound_files(payload)
    return payload, digest


def _validated_controlled_stage_15_source_stage(
    source_stage_index: Path,
) -> tuple[Path, str]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("controlled Stage 15 source stage is invalid")
    try:
        resolved = source_stage_index.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != source_stage_index
            or not resolved.is_absolute()
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 1024 * 1024
        ):
            raise ConfigurationError("controlled Stage 15 source stage is invalid")
        digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 15 source stage is invalid") from None
    if digest != CONTROLLED_STAGE_15_SOURCE_STAGE_SHA256:
        raise ConfigurationError("controlled Stage 15 source stage changed")
    return resolved, digest


def _validate_local_release_candidate_15_bound_files(
    payload: dict[str, Any],
) -> None:
    expected = (
        (
            LOCAL_RELEASE_CANDIDATE_15_PROJECT_BASE,
            LOCAL_RELEASE_CANDIDATE_15_PROJECT_BASE_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_PROJECT_GENERATOR,
            LOCAL_RELEASE_CANDIDATE_15_PROJECT_GENERATOR_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_SLIDE06_TEMPLATE,
            LOCAL_RELEASE_CANDIDATE_15_SLIDE06_TEMPLATE_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_SOURCE_PREPARATION,
            LOCAL_RELEASE_CANDIDATE_15_SOURCE_PREPARATION_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_SOURCE_USE_AUTHORITY,
            LOCAL_RELEASE_CANDIDATE_15_SOURCE_USE_AUTHORITY_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_REGISTRY_STAGE_BINDING,
            LOCAL_RELEASE_CANDIDATE_15_REGISTRY_STAGE_BINDING_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION,
            LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_BATCH_PREFLIGHT,
            LOCAL_RELEASE_CANDIDATE_15_BATCH_PREFLIGHT_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_CONTENT_ACTIVATION,
            LOCAL_RELEASE_CANDIDATE_15_CONTENT_ACTIVATION_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_REMAINING_COPY_APPLICATION,
            LOCAL_RELEASE_CANDIDATE_15_REMAINING_COPY_APPLICATION_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_ARTWORK_1042_COPY_APPLICATION,
            LOCAL_RELEASE_CANDIDATE_15_ARTWORK_1042_COPY_APPLICATION_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_APPROVED_REGISTRY,
            LOCAL_RELEASE_CANDIDATE_15_APPROVED_REGISTRY_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA,
            LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_REQUEST,
            LOCAL_RELEASE_CANDIDATE_15_REQUEST_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_READINESS,
            LOCAL_RELEASE_CANDIDATE_15_READINESS_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_RECOVERY_APPROVAL,
            LOCAL_RELEASE_CANDIDATE_15_RECOVERY_APPROVAL_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_FAILED_ATTEMPT,
            LOCAL_RELEASE_CANDIDATE_15_FAILED_ATTEMPT_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_FIRST_FAILED_ATTEMPT,
            LOCAL_RELEASE_CANDIDATE_15_FIRST_FAILED_ATTEMPT_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V1_MARKER,
            LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V1_MARKER_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V2_MARKER,
            LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V2_MARKER_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RESULT,
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RESULT_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_VISUAL_QA,
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_VISUAL_QA_SHA256,
        ),
        (
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RECEIPT,
            LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RECEIPT_SHA256,
        ),
    )
    for path, expected_sha256 in expected:
        if _controlled_stage_15_file_sha256(path) != expected_sha256:
            raise ConfigurationError("local Release Candidate binding changed")
    if (
        _controlled_stage_15_file_sha256(
            LOCAL_RELEASE_CANDIDATE_15_PREEXECUTION_BINDING
        )
        != payload.get("preexecution_binding_sha256")
    ):
        raise ConfigurationError(
            "local Release Candidate preexecution binding changed"
        )
    if (
        _controlled_stage_15_file_sha256(Path(__file__))
        != payload.get("runtime_config_sha256")
    ):
        raise ConfigurationError("local Release Candidate runtime lock changed")
    if (
        _controlled_stage_15_file_sha256(LOCAL_RELEASE_CANDIDATE_15_EXECUTOR)
        != payload.get("executor_sha256")
    ):
        raise ConfigurationError("local Release Candidate executor changed")


def _read_local_release_candidate_15_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != LOCAL_RELEASE_CANDIDATE_15_MARKER
    ):
        raise ConfigurationError("local Release Candidate authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError(
                "local Release Candidate authorization is invalid"
            )
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 32768
        ):
            raise ConfigurationError(
                "local Release Candidate authorization is invalid"
            )
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError(
            "local Release Candidate authorization is invalid"
        ) from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("local Release Candidate authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError(
                    "local Release Candidate authorization is invalid"
                )
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError(
            "local Release Candidate authorization is invalid"
        ) from None
    expected_keys = {
        "schema", "status", "decision_sha256", "request_sha256",
        "readiness_sha256", "recovery_approval_sha256",
        "failed_attempt_sha256", "first_failed_attempt_sha256",
        "stage_15_result_sha256",
        "stage_15_visual_qa_sha256", "stage_15_receipt_sha256",
        "preexecution_binding_sha256", "stage", "artwork_ids", "mode",
        "cli_mode", "selected_output_ids", "expected_media_master_output_count",
        "preview_watermark_present", "release_candidate_not_release",
        "fresh_v3_completion", "preserved_v1_marker_sha256",
        "preserved_v2_marker_sha256", "marketplace_release_readiness",
        "local_visual_candidate_data_gate",
        "shared_source_sha256_by_artwork", "source_stage_index_sha256",
        "product_data_sha256", "runtime_binding_sha256", "project_base_sha256",
        "project_generator_sha256", "runtime_config_sha256", "executor_sha256",
        "slide06_template_sha256", "source_preparation_receipt_sha256",
        "source_use_authority_sha256", "registry_stage_binding_sha256",
        "stage_projection_sha256", "stage_projection_digest",
        "batch_preflight_sha256", "content_activation_sha256",
        "remaining_14_copy_application_sha256",
        "artwork_1042_copy_application_sha256", "approved_registry_sha256",
        "created_at",
    }
    expected_sources = dict(
        LOCAL_RELEASE_CANDIDATE_15_SHARED_SOURCE_SHA256_BY_ARTWORK
    )
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != LOCAL_RELEASE_CANDIDATE_15_SCHEMA
        or payload.get("status") != LOCAL_RELEASE_CANDIDATE_15_STATUS
        or payload.get("decision_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_DECISION_SHA256
        or payload.get("request_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_REQUEST_SHA256
        or payload.get("readiness_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_READINESS_SHA256
        or payload.get("recovery_approval_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_RECOVERY_APPROVAL_SHA256
        or payload.get("failed_attempt_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_FAILED_ATTEMPT_SHA256
        or payload.get("first_failed_attempt_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_FIRST_FAILED_ATTEMPT_SHA256
        or payload.get("stage_15_result_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RESULT_SHA256
        or payload.get("stage_15_visual_qa_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_STAGE_15_VISUAL_QA_SHA256
        or payload.get("stage_15_receipt_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_STAGE_15_RECEIPT_SHA256
        or not _is_lower_hex64(payload.get("preexecution_binding_sha256"))
        or payload.get("stage") != LOCAL_RELEASE_CANDIDATE_15_STAGE
        or payload.get("artwork_ids")
        != list(LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS)
        or payload.get("mode") != "release-candidate"
        or payload.get("cli_mode") != LOCAL_RELEASE_CANDIDATE_15_MODE
        or payload.get("selected_output_ids")
        != list(LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS)
        or payload.get("expected_media_master_output_count")
        != LOCAL_RELEASE_CANDIDATE_15_MEDIA_MASTER_OUTPUT_COUNT
        or payload.get("preview_watermark_present") is not False
        or payload.get("release_candidate_not_release") is not True
        or payload.get("fresh_v3_completion") is not True
        or payload.get("preserved_v1_marker_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V1_MARKER_SHA256
        or payload.get("preserved_v2_marker_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_PRESERVED_V2_MARKER_SHA256
        or payload.get("marketplace_release_readiness") != "BLOCKED"
        or payload.get("local_visual_candidate_data_gate") != "PASS_REQUIRED"
        or payload.get("shared_source_sha256_by_artwork") != expected_sources
        or payload.get("source_stage_index_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_SOURCE_STAGE_SHA256
        or payload.get("product_data_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_PRODUCT_DATA_SHA256
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_PROJECT_GENERATOR_SHA256
        or not _is_lower_hex64(payload.get("runtime_config_sha256"))
        or not _is_lower_hex64(payload.get("executor_sha256"))
        or payload.get("slide06_template_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_SLIDE06_TEMPLATE_SHA256
        or payload.get("source_preparation_receipt_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_SOURCE_PREPARATION_SHA256
        or payload.get("source_use_authority_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_SOURCE_USE_AUTHORITY_SHA256
        or payload.get("registry_stage_binding_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_REGISTRY_STAGE_BINDING_SHA256
        or payload.get("stage_projection_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION_SHA256
        or payload.get("stage_projection_digest")
        != LOCAL_RELEASE_CANDIDATE_15_STAGE_PROJECTION_DIGEST
        or payload.get("batch_preflight_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_BATCH_PREFLIGHT_SHA256
        or payload.get("content_activation_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_CONTENT_ACTIVATION_SHA256
        or payload.get("remaining_14_copy_application_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_REMAINING_COPY_APPLICATION_SHA256
        or payload.get("artwork_1042_copy_application_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_ARTWORK_1042_COPY_APPLICATION_SHA256
        or payload.get("approved_registry_sha256")
        != LOCAL_RELEASE_CANDIDATE_15_APPROVED_REGISTRY_SHA256
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("local Release Candidate authorization is invalid")
    if (
        _controlled_stage_15_file_sha256(LOCAL_RELEASE_CANDIDATE_15_DECISION)
        != LOCAL_RELEASE_CANDIDATE_15_DECISION_SHA256
    ):
        raise ConfigurationError("local Release Candidate decision changed")
    _validate_local_release_candidate_15_bound_files(payload)
    return payload, digest


def _validated_local_release_candidate_15_source_stage(
    source_stage_index: Path,
) -> tuple[Path, str]:
    resolved, digest = _validated_controlled_stage_15_source_stage(
        source_stage_index
    )
    if digest != LOCAL_RELEASE_CANDIDATE_15_SOURCE_STAGE_SHA256:
        raise ConfigurationError("local Release Candidate source stage changed")
    return resolved, digest


@contextmanager
def authorized_one_local_preview(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact Artwork-1042 Preview capability."""

    if _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None:
        raise ConfigurationError("one local Preview authorization is already active")
    if _CONTROLLED_STAGE_1_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _CONTROLLED_STAGE_5_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _CONTROLLED_STAGE_15_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("one local Preview target is invalid") from None
    payload, marker_sha256 = _read_one_local_preview_marker(marker_path)
    stage_path, stage_sha256 = _validated_preview_source_stage(
        source_stage_index,
        expected_sha256=payload["source_stage_index_sha256"],
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != one_local_preview_arguments(stage_path)
    ):
        raise ConfigurationError("one local Preview arguments are invalid")
    permit = _OneLocalPreviewPermit(
        capability=_ONE_LOCAL_PREVIEW_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _ONE_LOCAL_PREVIEW_CONTEXT.set(permit)
    try:
        yield
    finally:
        _ONE_LOCAL_PREVIEW_CONTEXT.reset(token)


def one_local_preview_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact stage-bound one-shot capability without exposing paths."""

    permit = _ONE_LOCAL_PREVIEW_CONTEXT.get()
    if (
        type(permit) is not _OneLocalPreviewPermit
        or permit.capability is not _ONE_LOCAL_PREVIEW_CAPABILITY
        or permit.marker_path != ONE_LOCAL_PREVIEW_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_one_local_preview_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_preview_source_stage(
            permit.source_stage_index,
            expected_sha256=permit.source_stage_index_sha256,
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == one_local_preview_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


@contextmanager
def authorized_controlled_stage_1(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact Artwork-1042 Stage 1 capability."""

    if _CONTROLLED_STAGE_1_CONTEXT.get() is not None:
        raise ConfigurationError("controlled Stage 1 authorization is already active")
    if _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _CONTROLLED_STAGE_5_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _CONTROLLED_STAGE_15_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    if _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get() is not None:
        raise ConfigurationError("another generator capability is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 1 target is invalid") from None
    payload, marker_sha256 = _read_controlled_stage_1_marker(marker_path)
    stage_path, stage_sha256 = _validated_controlled_stage_1_source_stage(
        source_stage_index
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != controlled_stage_1_arguments(stage_path)
        or payload["source_stage_index_sha256"] != stage_sha256
    ):
        raise ConfigurationError("controlled Stage 1 arguments are invalid")
    permit = _ControlledStage1Permit(
        capability=_CONTROLLED_STAGE_1_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _CONTROLLED_STAGE_1_CONTEXT.set(permit)
    try:
        yield
    finally:
        _CONTROLLED_STAGE_1_CONTEXT.reset(token)


def controlled_stage_1_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact Stage 1 capability without exposing a local path."""

    permit = _CONTROLLED_STAGE_1_CONTEXT.get()
    if (
        type(permit) is not _ControlledStage1Permit
        or permit.capability is not _CONTROLLED_STAGE_1_CAPABILITY
        or permit.marker_path != CONTROLLED_STAGE_1_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_controlled_stage_1_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_controlled_stage_1_source_stage(
            permit.source_stage_index
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == controlled_stage_1_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


@contextmanager
def authorized_controlled_stage_5(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact five-artwork Stage 5 capability."""

    if _CONTROLLED_STAGE_5_CONTEXT.get() is not None:
        raise ConfigurationError("controlled Stage 5 authorization is already active")
    if (
        _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_1_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_15_CONTEXT.get() is not None
        or _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get() is not None
    ):
        raise ConfigurationError("another generator capability is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 5 target is invalid") from None
    payload, marker_sha256 = _read_controlled_stage_5_marker(marker_path)
    stage_path, stage_sha256 = _validated_controlled_stage_5_source_stage(
        source_stage_index
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != controlled_stage_5_arguments(stage_path)
        or payload["source_stage_index_sha256"] != stage_sha256
    ):
        raise ConfigurationError("controlled Stage 5 arguments are invalid")
    permit = _ControlledStage5Permit(
        capability=_CONTROLLED_STAGE_5_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _CONTROLLED_STAGE_5_CONTEXT.set(permit)
    try:
        yield
    finally:
        _CONTROLLED_STAGE_5_CONTEXT.reset(token)


def controlled_stage_5_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact Stage 5 capability without exposing local paths."""

    permit = _CONTROLLED_STAGE_5_CONTEXT.get()
    if (
        type(permit) is not _ControlledStage5Permit
        or permit.capability is not _CONTROLLED_STAGE_5_CAPABILITY
        or permit.marker_path != CONTROLLED_STAGE_5_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_controlled_stage_5_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_controlled_stage_5_source_stage(
            permit.source_stage_index
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == controlled_stage_5_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


@contextmanager
def authorized_controlled_stage_15(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact all-15 Stage 15 capability."""

    if _CONTROLLED_STAGE_15_CONTEXT.get() is not None:
        raise ConfigurationError("controlled Stage 15 authorization is already active")
    if (
        _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_1_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_5_CONTEXT.get() is not None
        or _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get() is not None
    ):
        raise ConfigurationError("another generator capability is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("controlled Stage 15 target is invalid") from None
    payload, marker_sha256 = _read_controlled_stage_15_marker(marker_path)
    stage_path, stage_sha256 = _validated_controlled_stage_15_source_stage(
        source_stage_index
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != controlled_stage_15_arguments(stage_path)
        or payload["source_stage_index_sha256"] != stage_sha256
    ):
        raise ConfigurationError("controlled Stage 15 arguments are invalid")
    permit = _ControlledStage15Permit(
        capability=_CONTROLLED_STAGE_15_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _CONTROLLED_STAGE_15_CONTEXT.set(permit)
    try:
        yield
    finally:
        _CONTROLLED_STAGE_15_CONTEXT.reset(token)


def controlled_stage_15_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact Stage 15 capability without exposing local paths."""

    permit = _CONTROLLED_STAGE_15_CONTEXT.get()
    if (
        type(permit) is not _ControlledStage15Permit
        or permit.capability is not _CONTROLLED_STAGE_15_CAPABILITY
        or permit.marker_path != CONTROLLED_STAGE_15_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_controlled_stage_15_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_controlled_stage_15_source_stage(
            permit.source_stage_index
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == controlled_stage_15_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


@contextmanager
def authorized_local_release_candidate_15(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact local all-15 Release Candidate."""

    if _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get() is not None:
        raise ConfigurationError(
            "local Release Candidate authorization is already active"
        )
    if (
        _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_1_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_5_CONTEXT.get() is not None
        or _CONTROLLED_STAGE_15_CONTEXT.get() is not None
    ):
        raise ConfigurationError("another generator capability is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("local Release Candidate target is invalid") from None
    payload, marker_sha256 = _read_local_release_candidate_15_marker(marker_path)
    stage_path, stage_sha256 = _validated_local_release_candidate_15_source_stage(
        source_stage_index
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != local_release_candidate_15_arguments(stage_path)
        or payload["source_stage_index_sha256"] != stage_sha256
    ):
        raise ConfigurationError("local Release Candidate arguments are invalid")
    permit = _LocalReleaseCandidate15Permit(
        capability=_LOCAL_RELEASE_CANDIDATE_15_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.set(permit)
    try:
        yield
    finally:
        _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.reset(token)


def local_release_candidate_15_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact local Release Candidate without exposing paths."""

    permit = _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get()
    if (
        type(permit) is not _LocalReleaseCandidate15Permit
        or permit.capability is not _LOCAL_RELEASE_CANDIDATE_15_CAPABILITY
        or permit.marker_path != LOCAL_RELEASE_CANDIDATE_15_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_local_release_candidate_15_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_local_release_candidate_15_source_stage(
            permit.source_stage_index
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == local_release_candidate_15_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


def enforce_stabilization_execution_lock(*, validate_config_only: bool) -> None:
    """Permit validation while blocking every output-producing entry point."""

    if validate_config_only:
        return
    permit = _ONE_LOCAL_PREVIEW_CONTEXT.get()
    if (
        type(permit) is _OneLocalPreviewPermit
        and permit.capability is _ONE_LOCAL_PREVIEW_CAPABILITY
        and permit.marker_path == ONE_LOCAL_PREVIEW_MARKER
        and _is_lower_hex64(permit.marker_sha256)
    ):
        _read_one_local_preview_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        return
    stage_permit = _CONTROLLED_STAGE_1_CONTEXT.get()
    if (
        type(stage_permit) is _ControlledStage1Permit
        and stage_permit.capability is _CONTROLLED_STAGE_1_CAPABILITY
        and stage_permit.marker_path == CONTROLLED_STAGE_1_MARKER
        and _is_lower_hex64(stage_permit.marker_sha256)
    ):
        _read_controlled_stage_1_marker(
            stage_permit.marker_path,
            expected_sha256=stage_permit.marker_sha256,
        )
        return
    stage_5_permit = _CONTROLLED_STAGE_5_CONTEXT.get()
    if (
        type(stage_5_permit) is _ControlledStage5Permit
        and stage_5_permit.capability is _CONTROLLED_STAGE_5_CAPABILITY
        and stage_5_permit.marker_path == CONTROLLED_STAGE_5_MARKER
        and _is_lower_hex64(stage_5_permit.marker_sha256)
    ):
        _read_controlled_stage_5_marker(
            stage_5_permit.marker_path,
            expected_sha256=stage_5_permit.marker_sha256,
        )
        return
    stage_15_permit = _CONTROLLED_STAGE_15_CONTEXT.get()
    if (
        type(stage_15_permit) is _ControlledStage15Permit
        and stage_15_permit.capability is _CONTROLLED_STAGE_15_CAPABILITY
        and stage_15_permit.marker_path == CONTROLLED_STAGE_15_MARKER
        and _is_lower_hex64(stage_15_permit.marker_sha256)
    ):
        _read_controlled_stage_15_marker(
            stage_15_permit.marker_path,
            expected_sha256=stage_15_permit.marker_sha256,
        )
        return
    release_candidate_permit = _LOCAL_RELEASE_CANDIDATE_15_CONTEXT.get()
    if (
        type(release_candidate_permit) is _LocalReleaseCandidate15Permit
        and release_candidate_permit.capability
        is _LOCAL_RELEASE_CANDIDATE_15_CAPABILITY
        and release_candidate_permit.marker_path
        == LOCAL_RELEASE_CANDIDATE_15_MARKER
        and _is_lower_hex64(release_candidate_permit.marker_sha256)
    ):
        _read_local_release_candidate_15_marker(
            release_candidate_permit.marker_path,
            expected_sha256=release_candidate_permit.marker_sha256,
        )
        return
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
