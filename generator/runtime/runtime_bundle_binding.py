"""Public import surface for the practical runtime-binding verifier.

The implementation lives beside the launcher so both entry points share one
fail-closed contract without a second parser or identity authority.
"""

from runtime_bundle_entry import (
    APPLICATION_SITE_SCHEMA,
    BINDING_ENVIRONMENT,
    BINDING_SCHEMA,
    LOCAL_BINDING_NAME,
    PRACTICAL_PINS,
    PracticalPins,
    RuntimeBindingError,
    VerifiedRuntimeBinding,
    verify_binding,
)

__all__ = [
    "APPLICATION_SITE_SCHEMA",
    "BINDING_ENVIRONMENT",
    "BINDING_SCHEMA",
    "LOCAL_BINDING_NAME",
    "PRACTICAL_PINS",
    "PracticalPins",
    "RuntimeBindingError",
    "VerifiedRuntimeBinding",
    "verify_binding",
]
