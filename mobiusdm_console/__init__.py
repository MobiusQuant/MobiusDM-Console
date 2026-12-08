"""MobiusDM Console — Open-Source Deep-Think Raw-OHLCV Multimodal Quant Research Suite.

Built for the MobiusDM-v2 open-source model family (`MobiusDM-v2-Lite-4B` & `MobiusDM-v2-Pro-4B`):
  - Pure raw OHLCV perception (ZERO external technical indicators)
  - 6-step transparent quantitative reasoning (<mobius_think> -> <mobiusdm_report> -> <decision_json>)
  - 4-way anti-shortcut defense built directly into merged model weights
  - Single unified checkpoint (ZERO standalone ONNX models, ZERO independent decision heads)
"""

from mobiusdm_console.patching import (
    N_SOFT_TOKENS_LITE,
    N_SOFT_TOKENS_PRO,
    WIN_LEN,
    compute_raw_atr24_pct,
    encode_utc_clock,
    normalize_raw_ohlcv_stream,
    pack_patch_inputs,
)
from mobiusdm_console.prompts import (
    ANTI_SHORTCUT_ATTACKS,
    DEEP_THINK_REFUSAL,
    DEEP_THINK_SYSTEM_PROMPT,
    REQUIRED_DECISION_KEYS_V2,
    REQUIRED_SECTIONS_BY_VERSION,
    REQUIRED_THINK_STEPS,
    SUPPORTED_VERSIONS,
    audit_v2_output,
    build_v2_user_prompt,
    extract_market_anchor,
    extract_think_steps,
    parse_v2_response,
)

__version__ = "1.1.0"

__all__ = [
    "__version__",
    "SUPPORTED_VERSIONS",
    "WIN_LEN",
    "N_SOFT_TOKENS_LITE",
    "N_SOFT_TOKENS_PRO",
    "compute_raw_atr24_pct",
    "encode_utc_clock",
    "normalize_raw_ohlcv_stream",
    "pack_patch_inputs",
    "DEEP_THINK_SYSTEM_PROMPT",
    "DEEP_THINK_REFUSAL",
    "REQUIRED_THINK_STEPS",
    "REQUIRED_SECTIONS_BY_VERSION",
    "REQUIRED_DECISION_KEYS_V2",
    "ANTI_SHORTCUT_ATTACKS",
    "extract_market_anchor",
    "build_v2_user_prompt",
    "extract_think_steps",
    "parse_v2_response",
    "audit_v2_output",
]
