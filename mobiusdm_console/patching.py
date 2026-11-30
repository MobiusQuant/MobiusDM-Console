"""Pure Raw-OHLCV Scale-Invariant Normalization & Minimal 1-Layer Linear Patch Projector.

Architectural Guarantees:
- 100% parameter-free, price- and volume-scale invariant normalization with ZERO external indicators.
- RawOHLCVLinearPatcher is strictly a single linear projection (0 hidden layers, 0 nonlinear activations,
  0 temporal convolutions/attention, 0 decision heads).
- Supports v2_lite (single-coin, use_btc=False -> 65 soft tokens, 0.99 MB BF16)
  and v2_pro (target + BTC, use_btc=True -> 97 soft tokens, 2.42 MB BF16).
"""

from __future__ import annotations

import datetime as _dt
import math
from typing import Any

import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:  # Allows running numpy-only preprocessing utilities without PyTorch installed
    torch = None  # type: ignore[assignment]
    nn = None  # type: ignore[assignment]

WIN_LEN = 256
CHANNELS_PER_BAR = 8
TARGET_PATCH_SIZE = 8   # 256 / 8  = 32 tokens per target stream
BTC_PATCH_SIZE = 16     # 256 / 16 = 16 tokens per BTC stream
N_TARGET_TOKENS = WIN_LEN // TARGET_PATCH_SIZE  # 32
N_BTC_TOKENS = WIN_LEN // BTC_PATCH_SIZE        # 16
N_META_TOKENS = 1
N_SOFT_TOKENS_LITE = 2 * N_TARGET_TOKENS + N_META_TOKENS                    # 65
N_SOFT_TOKENS_PRO = 2 * N_TARGET_TOKENS + 2 * N_BTC_TOKENS + N_META_TOKENS  # 97


def encode_utc_clock(timestamp_utc: int | float | str | _dt.datetime | None) -> np.ndarray:
    """Encode UTC timestamp into [sin_hour, cos_hour, sin_weekday, cos_weekday]."""
    if timestamp_utc is None:
        return np.zeros((4,), dtype=np.float32)
    if isinstance(timestamp_utc, _dt.datetime):
        dt = timestamp_utc.astimezone(_dt.timezone.utc) if timestamp_utc.tzinfo else timestamp_utc.replace(tzinfo=_dt.timezone.utc)
    elif isinstance(timestamp_utc, str):
        dt = _dt.datetime.fromisoformat(timestamp_utc.replace("Z", "+00:00"))
        dt = dt.astimezone(_dt.timezone.utc) if dt.tzinfo else dt.replace(tzinfo=_dt.timezone.utc)
    else:
        ts = float(timestamp_utc)
        if ts > 1e11:
            ts /= 1000.0
        dt = _dt.datetime.fromtimestamp(ts, tz=_dt.timezone.utc)
    h = float(dt.hour) + float(dt.minute) / 60.0
    wd = float(dt.weekday())
    return np.array(
        [
            math.sin(2.0 * math.pi * h / 24.0),
            math.cos(2.0 * math.pi * h / 24.0),
            math.sin(2.0 * math.pi * wd / 7.0),
            math.cos(2.0 * math.pi * wd / 7.0),
        ],
        dtype=np.float32,
    )


def compute_raw_atr24_pct(ohlcv: np.ndarray) -> tuple[float, float]:
    """Compute last close price and elementary 24-bar average true range % purely from raw OHLCV."""
    x = np.asarray(ohlcv, dtype=np.float64)
    if x.ndim == 3:
        x = x[0]
    tail = x[-25:]
    h, l, c = tail[:, 1], tail[:, 2], tail[:, 3]
    prev_c = np.concatenate([[c[0]], c[:-1]])
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    atr24 = float(np.mean(tr[-24:]))
    last_c = float(max(c[-1], 1e-12))
    return last_c, max(atr24 / last_c, 1e-4)


def normalize_raw_ohlcv_stream(ohlcv: np.ndarray) -> tuple[np.ndarray, float]:
    """Convert raw (>=256, 5) [O, H, L, C, V] stream into 8 scale-invariant elementary channels."""
    x = np.asarray(ohlcv, dtype=np.float64)
    if x.ndim == 3:
        x = x[0]
    if x.ndim != 2 or x.shape[1] != 5 or x.shape[0] < WIN_LEN:
        raise ValueError(f"Expected raw OHLCV of shape (>={WIN_LEN}, 5), got {x.shape}")
    x = x[-WIN_LEN:]

    o = np.maximum(x[:, 0], 1e-12)
    h = np.maximum(x[:, 1], 1e-12)
    l = np.maximum(x[:, 2], 1e-12)
    c = np.maximum(x[:, 3], 1e-12)
    v = np.maximum(x[:, 4], 0.0)

    c_ref, atr24_pct = compute_raw_atr24_pct(x)
    prev_c = np.concatenate([[c[0]], c[:-1]])
    v_denom = max(float(np.mean(v)), 1e-12)

    ch = np.empty((WIN_LEN, CHANNELS_PER_BAR), dtype=np.float32)
    ch[:, 0] = np.clip(np.log(o / c_ref) / 0.25, -4.0, 4.0)
    ch[:, 1] = np.clip(np.log(h / c_ref) / 0.25, -4.0, 4.0)
    ch[:, 2] = np.clip(np.log(l / c_ref) / 0.25, -4.0, 4.0)
    ch[:, 3] = np.clip(np.log(c / c_ref) / 0.25, -4.0, 4.0)
    ch[:, 4] = np.clip(np.log(c / prev_c) / max(atr24_pct * 4.0, 1e-4), -4.0, 4.0)
    ch[:, 5] = np.clip(np.log(np.maximum(h, l) / l) / max(atr24_pct * 4.0, 1e-4), 0.0, 4.0)
    ch[:, 6] = np.clip(np.log((v + 1e-4 * v_denom) / v_denom) / 3.0, -3.0, 3.0)
    ch[:, 7] = np.clip(np.log(c / c_ref) / max(atr24_pct * 16.0, 1e-4), -4.0, 4.0)
    return ch, atr24_pct


def pack_patch_inputs(
    ohlcv_1h: np.ndarray,
    ohlcv_15m: np.ndarray,
    btc_1h: np.ndarray | None = None,
    btc_15m: np.ndarray | None = None,
    timestamp_utc: int | float | str | _dt.datetime | np.ndarray | None = None,
    use_btc: bool = True,
) -> dict[str, np.ndarray]:
    """Pack raw OHLCV + UTC clock into unprojected linear patch arrays (Lite or Pro)."""
    t1h_ch, atr_t1h = normalize_raw_ohlcv_stream(ohlcv_1h)
    t15_ch, atr_t15 = normalize_raw_ohlcv_stream(ohlcv_15m)

    if isinstance(timestamp_utc, np.ndarray):
        t_sc = np.asarray(timestamp_utc, dtype=np.float32).reshape(-1)[:4]
    else:
        t_sc = encode_utc_clock(timestamp_utc)

    out: dict[str, np.ndarray] = {
        "t1h_patches": t1h_ch.reshape(N_TARGET_TOKENS, TARGET_PATCH_SIZE * CHANNELS_PER_BAR),
        "t15_patches": t15_ch.reshape(N_TARGET_TOKENS, TARGET_PATCH_SIZE * CHANNELS_PER_BAR),
    }

    if use_btc:
        if btc_1h is None or btc_15m is None:
            raise ValueError("v2_pro (use_btc=True) requires btc_1h and btc_15m raw OHLCV inputs.")
        b1h_ch, atr_b1h = normalize_raw_ohlcv_stream(btc_1h)
        b15_ch, _ = normalize_raw_ohlcv_stream(btc_15m)
        out["b1h_patches"] = b1h_ch.reshape(N_BTC_TOKENS, BTC_PATCH_SIZE * CHANNELS_PER_BAR)
        out["b15_patches"] = b15_ch.reshape(N_BTC_TOKENS, BTC_PATCH_SIZE * CHANNELS_PER_BAR)
        out["meta_vec"] = np.array(
            [
                t_sc[0],
                t_sc[1],
                t_sc[2],
                t_sc[3],
                float(np.clip((math.log(max(atr_t1h, 1e-4)) + 4.5) / 1.5, -3.0, 3.0)),
                float(np.clip((math.log(max(atr_t15, 1e-4)) + 5.5) / 1.5, -3.0, 3.0)),
                float(np.clip((math.log(max(atr_b1h, 1e-4)) + 4.5) / 1.5, -3.0, 3.0)),
                float(np.clip(math.log(max(atr_t1h, 1e-4) / max(atr_b1h, 1e-4)) / 1.5, -3.0, 3.0)),
            ],
            dtype=np.float32,
        )
    else:
        out["meta_vec"] = np.array(
            [
                t_sc[0],
                t_sc[1],
                t_sc[2],
                t_sc[3],
                float(np.clip((math.log(max(atr_t1h, 1e-4)) + 4.5) / 1.5, -3.0, 3.0)),
                float(np.clip((math.log(max(atr_t15, 1e-4)) + 5.5) / 1.5, -3.0, 3.0)),
            ],
            dtype=np.float32,
        )
    return out


if nn is not None:

    class _RMSNorm(nn.Module):
        def __init__(self, dim: int, init_scale: float = 0.025, eps: float = 1e-6):
            super().__init__()
            self.weight = nn.Parameter(torch.full((dim,), float(init_scale)))
            self.eps = eps

        def forward(self, x: "torch.Tensor") -> "torch.Tensor":
            xf = x.float()
            rms = torch.rsqrt(xf.pow(2).mean(dim=-1, keepdim=True) + self.eps)
            return (xf * rms).to(x.dtype) * self.weight.to(x.dtype)

    class RawOHLCVLinearPatcher(nn.Module):
        """Strictly 1-Layer Linear Raw-OHLCV Patch Projector (0 hidden layers, 0 activations, 0 heads)."""

        def __init__(self, hidden_size: int = 2560, use_btc: bool = True, init_embed_rms: float = 0.025):
            super().__init__()
            self.hidden_size = int(hidden_size)
            self.use_btc = bool(use_btc)
            self.n_soft_tokens = N_SOFT_TOKENS_PRO if self.use_btc else N_SOFT_TOKENS_LITE
            meta_dim = 8 if self.use_btc else 6

            self.proj_t1h = nn.Linear(TARGET_PATCH_SIZE * CHANNELS_PER_BAR, self.hidden_size, bias=True)
            self.proj_t15 = nn.Linear(TARGET_PATCH_SIZE * CHANNELS_PER_BAR, self.hidden_size, bias=True)
            if self.use_btc:
                self.proj_b1h = nn.Linear(BTC_PATCH_SIZE * CHANNELS_PER_BAR, self.hidden_size, bias=True)
                self.proj_b15 = nn.Linear(BTC_PATCH_SIZE * CHANNELS_PER_BAR, self.hidden_size, bias=True)
            self.proj_meta = nn.Linear(meta_dim, self.hidden_size, bias=True)
            self.pos_emb = nn.Parameter(torch.randn(1, self.n_soft_tokens, self.hidden_size) * 0.01)
            self.out_norm = _RMSNorm(self.hidden_size, init_scale=init_embed_rms)

            lins = [self.proj_t1h, self.proj_t15, self.proj_meta]
            if self.use_btc:
                lins.extend([self.proj_b1h, self.proj_b15])
            for lin in lins:
                nn.init.normal_(lin.weight, mean=0.0, std=0.02)
                nn.init.zeros_(lin.bias)

        def forward(self, patches: dict[str, "torch.Tensor"]) -> "torch.Tensor":
            dtype = self.proj_t1h.weight.dtype
            e_t1h = self.proj_t1h(patches["t1h_patches"].to(dtype))
            e_t15 = self.proj_t15(patches["t15_patches"].to(dtype))
            e_meta = self.proj_meta(patches["meta_vec"].to(dtype)).unsqueeze(1)
            if self.use_btc:
                e_b1h = self.proj_b1h(patches["b1h_patches"].to(dtype))
                e_b15 = self.proj_b15(patches["b15_patches"].to(dtype))
                tokens = torch.cat([e_t1h, e_t15, e_b1h, e_b15, e_meta], dim=1)
            else:
                tokens = torch.cat([e_t1h, e_t15, e_meta], dim=1)
            tokens = tokens + self.pos_emb.to(dtype)
            return self.out_norm(tokens)

        def architecture_summary(self) -> dict[str, Any]:
            total_params = sum(p.numel() for p in self.parameters())
            return {
                "type": "strict_single_layer_linear_patcher",
                "use_btc": self.use_btc,
                "hidden_layers": 0,
                "nonlinear_activations": 0,
                "decision_heads": 0,
                "n_soft_tokens": self.n_soft_tokens,
                "hidden_size": self.hidden_size,
                "total_params": int(total_params),
                "approx_bf16_mb": round(total_params * 2 / (1024 * 1024), 2),
            }
else:
    RawOHLCVLinearPatcher = None  # type: ignore[assignment]
