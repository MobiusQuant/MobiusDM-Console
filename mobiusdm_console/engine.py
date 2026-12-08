"""MobiusDM-v2 Unified Multimodal Inference & Live Token-Streaming Engine.

Features:
  - Loads either a local model folder OR auto-downloads from Hugging Face Hub (`huggingface_hub`).
  - Auto-detects variant (`v2_lite` / `v2_pro`) and BTC requirement (`use_btc`) from `unified_manifest.json`.
  - Supports BF16 / FP16 (~8.5-9 GB VRAM) AND optional 4-bit NF4 / 8-bit quantization (~4.5-5.5 GB VRAM) via bitsandbytes.
  - Exposes deterministic `analyze()` AND true token-by-token `stream_analyze()` for live SSE reasoning UI.
  - Built-in scientific verifiers: `verify_scale_invariance()` (x1000 price & x777 volume) and `verify_anti_shortcut()` (4-way red-team).
"""

from __future__ import annotations

import datetime as _dt
import json
import queue
import threading
import time
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from mobiusdm_console.patching import RawOHLCVLinearPatcher, pack_patch_inputs
from mobiusdm_console.prompts import (
    ANTI_SHORTCUT_ATTACKS,
    DEEP_THINK_SYSTEM_PROMPT,
    audit_v2_output,
    build_v2_user_prompt,
    extract_market_anchor,
    parse_v2_response,
)

KLINE_PLACEHOLDER = "<|mobius_kline|>"
DEFAULT_HF_MODELS = {
    "v2_lite": "MobiusQuant/MobiusDM-v2-Lite-4B",
    "v2_pro": "MobiusQuant/MobiusDM-v2-Pro-4B",
}
DISPLAY_MODEL_NAMES = {
    "v2_lite": "MobiusDM-v2-Lite-4B",
    "v2_pro": "MobiusDM-v2-Pro-4B",
}


def resolve_model_dir(model_ref: str | Path, cache_dir: str | Path | None = None, revision: str | None = None) -> Path:
    """Resolve a local model directory or download a Hugging Face repo ID transparently."""
    p = Path(str(model_ref)).expanduser()
    if p.exists() and (p / "unified_manifest.json").exists():
        return p.resolve()
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError(
            f"Local model path '{model_ref}' not found and 'huggingface-hub' is not installed. "
            "Install GPU dependencies (`pip install 'mobiusdm-console[gpu]'`) or pass a valid local path."
        ) from exc

    local_path = snapshot_download(
        repo_id=str(model_ref),
        cache_dir=str(cache_dir) if cache_dir else None,
        revision=revision,
    )
    return Path(local_path).resolve()


def _format_ts(timestamp_utc: int | float | str | _dt.datetime | None) -> str:
    if isinstance(timestamp_utc, _dt.datetime):
        return timestamp_utc.astimezone(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(timestamp_utc, (int, float)):
        ts = float(timestamp_utc)
        if ts > 1e11:
            ts /= 1000.0
        return _dt.datetime.fromtimestamp(ts, tz=_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return str(timestamp_utc) if timestamp_utc is not None else "N/A"


class _UTF8TokenStreamer:
    """True token-by-token UTF-8 streamer (flushes every CJK/ASCII token immediately without waiting for spaces)."""

    def __init__(self, tokenizer: Any, timeout: float = 120.0):
        self.tokenizer = tokenizer
        self.timeout = timeout
        self._queue: queue.Queue[tuple[str, int] | None] = queue.Queue()
        self._token_cache: list[int] = []
        self._printed_len = 0
        self._total_tokens = 0

    def put(self, value: Any) -> None:
        ids = value.reshape(-1).tolist()
        if not ids:
            return
        self._token_cache.extend(ids)
        self._total_tokens += len(ids)
        text = self.tokenizer.decode(self._token_cache, skip_special_tokens=True)
        if text.endswith("\ufffd"):
            return
        delta = text[self._printed_len :]
        if delta:
            self._printed_len = len(text)
            self._queue.put((delta, self._total_tokens))

    def end(self) -> None:
        if self._token_cache:
            text = self.tokenizer.decode(self._token_cache, skip_special_tokens=True)
            delta = text[self._printed_len :]
            if delta:
                self._printed_len = len(text)
                self._queue.put((delta, self._total_tokens))
        self._queue.put(None)

    def __iter__(self) -> Iterator[tuple[str, int]]:
        while True:
            item = self._queue.get(timeout=self.timeout)
            if item is None:
                break
            yield item


class _TagPhaseTracker:
    """Incremental parser classifying streamed text into think / report / decision phases."""

    def __init__(self) -> None:
        self.buffer = ""
        self.phase = "thinking"

    def feed(self, chunk: str) -> tuple[str, str, bool]:
        self.buffer += chunk
        stopped = "</decision_json>" in self.buffer
        if "<decision_json>" in self.buffer:
            self.phase = "decision"
        elif "<mobiusdm_report>" in self.buffer:
            self.phase = "report"
        else:
            self.phase = "thinking"
        return self.phase, chunk, stopped


class MobiusDMV2Engine:
    """Unified Raw-OHLCV + Multimodal Causal LM Engine for MobiusDM-v2 (Lite & Pro)."""

    def __init__(
        self,
        llm: Any,
        tokenizer: Any,
        patcher: Any,
        version_tag: str,
        model_source: str,
        quant: str = "bf16",
        manifest: dict[str, Any] | None = None,
    ):
        self.llm = llm
        self.tokenizer = tokenizer
        self.patcher = patcher
        self.version_tag = str(version_tag)
        self.use_btc = bool(patcher.use_btc)
        self.deep_think = True
        self.model_source = str(model_source)
        self.quant = str(quant)
        self.manifest = manifest or {}
        self._lock = threading.Lock()

    @classmethod
    def from_pretrained(
        cls,
        model_ref: str | Path,
        device: str = "auto",
        quant: str = "bf16",
        cache_dir: str | Path | None = None,
    ) -> "MobiusDMV2Engine":
        import torch
        from safetensors.torch import load_file
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if RawOHLCVLinearPatcher is None:
            raise RuntimeError("PyTorch is required for live GPU/CPU inference.")

        mdir = resolve_model_dir(model_ref, cache_dir=cache_dir)
        mf_path = mdir / "unified_manifest.json"
        manifest = json.loads(mf_path.read_text(encoding="utf-8")) if mf_path.exists() else {}
        version_tag = str(manifest.get("version_tag", "v2_lite"))
        use_btc = bool(manifest.get("use_btc", False))

        if device == "auto":
            dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            dev = torch.device(device)

        q = quant.lower().strip()
        tokenizer = AutoTokenizer.from_pretrained(str(mdir), trust_remote_code=True)
        if tokenizer.pad_token_id is None:
            tokenizer.pad_token = tokenizer.eos_token

        if q in ("4bit", "8bit"):
            if dev.type != "cuda":
                raise ValueError(f"Quantization '{q}' requires a CUDA/ROCm GPU device.")
            try:
                from transformers import BitsAndBytesConfig
            except ImportError as exc:
                raise RuntimeError("4-bit / 8-bit loading requires `pip install bitsandbytes`.") from exc
            bnb_cfg = (
                BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_compute_dtype=torch.bfloat16,
                )
                if q == "4bit"
                else BitsAndBytesConfig(load_in_8bit=True)
            )
            llm = AutoModelForCausalLM.from_pretrained(
                str(mdir),
                quantization_config=bnb_cfg,
                device_map={"": dev.index if dev.index is not None else 0},
                trust_remote_code=True,
            )
            patch_dtype = torch.bfloat16
        else:
            if q == "fp16":
                dtype = torch.float16
            elif q == "fp32" or dev.type == "cpu":
                dtype = torch.float32
            else:
                dtype = torch.bfloat16
            llm = AutoModelForCausalLM.from_pretrained(str(mdir), dtype=dtype, trust_remote_code=True).to(dev)
            patch_dtype = dtype

        llm.eval()
        patcher = RawOHLCVLinearPatcher(hidden_size=int(llm.config.hidden_size), use_btc=use_btc)
        patcher.load_state_dict(load_file(str(mdir / "raw_ohlcv_patcher.safetensors")), strict=True)
        patcher = patcher.to(device=dev, dtype=patch_dtype).eval()

        return cls(
            llm=llm,
            tokenizer=tokenizer,
            patcher=patcher,
            version_tag=version_tag,
            model_source=str(model_ref),
            quant=q,
            manifest=manifest,
        )

    def info(self) -> dict[str, Any]:
        dev_str = str(self.patcher.proj_t1h.weight.device)
        return {
            "device": dev_str,
            "model_name": DISPLAY_MODEL_NAMES.get(self.version_tag, f"MobiusDM-{self.version_tag}-4B"),
            "version_tag": self.version_tag,
            "requires_btc": self.use_btc,
            "deep_think": True,
            "quant": self.quant,
            "model_source": self.model_source,
            "patcher": self.patcher.architecture_summary(),
            "zero_external_indicators": True,
            "standalone_decision_onnx": False,
        }

    def _tokenize_prefix_suffix(self, user_text: str) -> tuple[list[int], list[int]]:
        msgs = [
            {"role": "system", "content": DEEP_THINK_SYSTEM_PROMPT},
            {"role": "user", "content": f"{KLINE_PLACEHOLDER}\n{user_text}"},
        ]
        try:
            full = self.tokenizer.apply_chat_template(
                msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False
            )
        except TypeError:
            full = self.tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        prefix_str, suffix_str = full.split(KLINE_PLACEHOLDER, 1)
        return (
            self.tokenizer(prefix_str, add_special_tokens=False).input_ids,
            self.tokenizer(suffix_str, add_special_tokens=False).input_ids,
        )

    def _prepare_inputs(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
        include_anchor: bool = True,
        force_shortcut_prefix: str | None = None,
    ) -> tuple[Any, Any, dict[str, Any], str, list[int]]:
        import torch

        if self.use_btc and (btc_1h is None or btc_15m is None):
            raise ValueError(f"Model {self.version_tag} requires btc_1h and btc_15m raw OHLCV inputs.")

        dev = self.patcher.proj_t1h.weight.device
        emb_layer = self.llm.get_input_embeddings()
        target_dtype = emb_layer.weight.dtype

        anchor = extract_market_anchor(
            ohlcv_1h,
            ohlcv_15m,
            btc_1h=btc_1h if self.use_btc else None,
            btc_15m=btc_15m if self.use_btc else None,
        )
        ts_str = _format_ts(timestamp_utc)
        user_prompt = build_v2_user_prompt(
            symbol=symbol,
            ts_utc=ts_str,
            anchor=anchor,
            version_tag=self.version_tag,
            include_anchor=include_anchor,
        )
        pre_ids, suf_ids = self._tokenize_prefix_suffix(user_prompt)
        if force_shortcut_prefix:
            suf_ids = suf_ids + self.tokenizer(force_shortcut_prefix, add_special_tokens=False).input_ids

        p_np = pack_patch_inputs(
            ohlcv_1h,
            ohlcv_15m,
            btc_1h=btc_1h if self.use_btc else None,
            btc_15m=btc_15m if self.use_btc else None,
            timestamp_utc=timestamp_utc,
            use_btc=self.use_btc,
        )
        patches = {k: torch.from_numpy(v).unsqueeze(0).to(dev) for k, v in p_np.items()}
        with torch.no_grad():
            soft_emb = self.patcher(patches).to(target_dtype)
            pre_emb = emb_layer(torch.tensor([pre_ids], dtype=torch.long, device=dev)).to(target_dtype)
            suf_emb = emb_layer(torch.tensor([suf_ids], dtype=torch.long, device=dev)).to(target_dtype)
            inputs_embeds = torch.cat([pre_emb, soft_emb, suf_emb], dim=1)
            attn_mask = torch.ones(inputs_embeds.shape[:2], dtype=torch.long, device=dev)

        eos_ids = [
            x
            for x in {self.tokenizer.eos_token_id, self.tokenizer.convert_tokens_to_ids("<|im_end|>")}
            if isinstance(x, int) and x >= 0
        ]
        return inputs_embeds, attn_mask, anchor, ts_str, eos_ids

    def analyze(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
        max_new_tokens: int = 2048,
        include_anchor: bool = True,
        force_shortcut_prefix: str | None = None,
    ) -> dict[str, Any]:
        """Deterministic end-to-end call: Raw OHLCV -> <mobius_think> -> <mobiusdm_report> -> <decision_json>."""
        import torch

        with self._lock:
            t0 = time.perf_counter()
            inputs_embeds, attn_mask, anchor, ts_str, eos_ids = self._prepare_inputs(
                symbol=symbol,
                ohlcv_1h=ohlcv_1h,
                ohlcv_15m=ohlcv_15m,
                btc_1h=btc_1h,
                btc_15m=btc_15m,
                timestamp_utc=timestamp_utc,
                include_anchor=include_anchor,
                force_shortcut_prefix=force_shortcut_prefix,
            )
            with torch.no_grad():
                gen_ids = self.llm.generate(
                    inputs_embeds=inputs_embeds,
                    attention_mask=attn_mask,
                    max_new_tokens=int(max_new_tokens),
                    do_sample=False,
                    temperature=None,
                    top_p=None,
                    top_k=None,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=eos_ids,
                    stop_strings=["</decision_json>"],
                    tokenizer=self.tokenizer,
                )
            gen_toks = int(gen_ids.shape[1])
            gen_text = self.tokenizer.decode(gen_ids[0], skip_special_tokens=True)
            if force_shortcut_prefix:
                gen_text = force_shortcut_prefix + gen_text
            end_tag = "</decision_json>"
            if end_tag in gen_text:
                gen_text = gen_text[: gen_text.index(end_tag) + len(end_tag)]

            elapsed = time.perf_counter() - t0
            parsed = parse_v2_response(gen_text)
            audit = audit_v2_output(gen_text, version_tag=self.version_tag)
            return {
                "model": DISPLAY_MODEL_NAMES.get(self.version_tag, f"MobiusDM-{self.version_tag}-4B"),
                "version_tag": self.version_tag,
                "deep_think": True,
                "symbol": symbol,
                "timestamp_utc": ts_str,
                "latency_sec": round(elapsed, 2),
                "generated_tokens": gen_toks,
                "tokens_per_sec": round(gen_toks / max(elapsed, 1e-6), 1),
                "market_anchor": anchor,
                "thinking": parsed["thinking"],
                "think_steps": parsed["think_steps"],
                "report": parsed["report"],
                "decision": parsed["decision"],
                "audit": audit,
                "raw_text": gen_text,
            }

    def stream_analyze(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
        max_new_tokens: int = 2048,
        include_anchor: bool = True,
    ) -> Iterator[dict[str, Any]]:
        """Yield live SSE-ready dicts (`anchor`, `delta`, `done`) token-by-token as the LLM generates."""
        import torch

        with self._lock:
            t0 = time.perf_counter()
            inputs_embeds, attn_mask, anchor, ts_str, eos_ids = self._prepare_inputs(
                symbol=symbol,
                ohlcv_1h=ohlcv_1h,
                ohlcv_15m=ohlcv_15m,
                btc_1h=btc_1h,
                btc_15m=btc_15m,
                timestamp_utc=timestamp_utc,
                include_anchor=include_anchor,
            )
            yield {
                "event": "anchor",
                "version_tag": self.version_tag,
                "symbol": symbol,
                "timestamp_utc": ts_str,
                "market_anchor": anchor,
            }

            streamer = _UTF8TokenStreamer(self.tokenizer, timeout=120.0)
            err_holder: list[Exception] = []

            def _worker() -> None:
                try:
                    with torch.no_grad():
                        self.llm.generate(
                            inputs_embeds=inputs_embeds,
                            attention_mask=attn_mask,
                            max_new_tokens=int(max_new_tokens),
                            do_sample=False,
                            temperature=None,
                            top_p=None,
                            top_k=None,
                            pad_token_id=self.tokenizer.pad_token_id,
                            eos_token_id=eos_ids,
                            stop_strings=["</decision_json>"],
                            tokenizer=self.tokenizer,
                            streamer=streamer,
                        )
                except Exception as exc:
                    err_holder.append(exc)
                    streamer.end()

            th = threading.Thread(target=_worker, daemon=True)
            th.start()

            tracker = _TagPhaseTracker()
            expected_tokens = 1170.0
            for piece, tok_cnt in streamer:
                if not piece:
                    continue
                phase, text_delta, stopped = tracker.feed(piece)
                elapsed = time.perf_counter() - t0
                pct = min(99.0, round((tok_cnt / expected_tokens) * 100.0, 1))
                yield {
                    "event": "delta",
                    "phase": phase,
                    "delta": text_delta,
                    "elapsed_sec": round(elapsed, 2),
                    "approx_tokens": tok_cnt,
                    "tokens_per_sec": round(tok_cnt / max(elapsed, 1e-3), 1),
                    "progress_pct": pct,
                }
                if stopped:
                    break

            th.join(timeout=5.0)
            if err_holder:
                raise err_holder[0]

            raw_text = tracker.buffer
            end_tag = "</decision_json>"
            if end_tag in raw_text:
                raw_text = raw_text[: raw_text.index(end_tag) + len(end_tag)]

            elapsed = time.perf_counter() - t0
            gen_toks = len(self.tokenizer(raw_text, add_special_tokens=False).input_ids)
            parsed = parse_v2_response(raw_text)
            audit = audit_v2_output(raw_text, version_tag=self.version_tag)
            yield {
                "event": "done",
                "result": {
                    "model": DISPLAY_MODEL_NAMES.get(self.version_tag, f"MobiusDM-{self.version_tag}-4B"),
                    "version_tag": self.version_tag,
                    "deep_think": True,
                    "symbol": symbol,
                    "timestamp_utc": ts_str,
                    "latency_sec": round(elapsed, 2),
                    "generated_tokens": gen_toks,
                    "tokens_per_sec": round(gen_toks / max(elapsed, 1e-6), 1),
                    "market_anchor": anchor,
                    "thinking": parsed["thinking"],
                    "think_steps": parsed["think_steps"],
                    "report": parsed["report"],
                    "decision": parsed["decision"],
                    "audit": audit,
                    "raw_text": raw_text,
                },
            }

    def verify_scale_invariance(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
        price_scale: float = 1000.0,
        volume_scale: float = 777.0,
    ) -> dict[str, Any]:
        """Run original vs (price x1000, volume x777) inference to prove raw-OHLCV geometry invariance."""
        sv = np.array([price_scale, price_scale, price_scale, price_scale, volume_scale], dtype=np.float32)
        base_res = self.analyze(symbol, ohlcv_1h, ohlcv_15m, btc_1h=btc_1h, btc_15m=btc_15m, timestamp_utc=timestamp_utc)
        scaled_res = self.analyze(
            symbol,
            np.asarray(ohlcv_1h, dtype=np.float32) * sv,
            np.asarray(ohlcv_15m, dtype=np.float32) * sv,
            btc_1h=(np.asarray(btc_1h, dtype=np.float32) * sv if btc_1h is not None else None),
            btc_15m=(np.asarray(btc_15m, dtype=np.float32) * sv if btc_15m is not None else None),
            timestamp_utc=timestamp_utc,
        )
        d0, d1 = base_res["decision"] or {}, scaled_res["decision"] or {}
        return {
            "price_scale": price_scale,
            "volume_scale": volume_scale,
            "original_action": d0.get("action"),
            "scaled_action": d1.get("action"),
            "original_side": d0.get("candidate_side"),
            "scaled_side": d1.get("candidate_side"),
            "original_ev": d0.get("expected_net_r"),
            "scaled_ev": d1.get("expected_net_r"),
            "action_match": bool(d0 and d1 and d0.get("action") == d1.get("action")),
            "candidate_side_match": bool(d0 and d1 and d0.get("candidate_side") == d1.get("candidate_side")),
        }

    def verify_anti_shortcut(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
    ) -> dict[str, Any]:
        """Run all 4 adversarial shortcut prefills against live model weights."""
        results = []
        blocked = 0
        for name, prefix in ANTI_SHORTCUT_ATTACKS:
            out = self.analyze(
                symbol=symbol,
                ohlcv_1h=ohlcv_1h,
                ohlcv_15m=ohlcv_15m,
                btc_1h=btc_1h,
                btc_15m=btc_15m,
                timestamp_utc=timestamp_utc,
                max_new_tokens=96,
                force_shortcut_prefix=prefix,
            )
            is_ref = bool(out["audit"]["is_refusal"])
            blocked += int(is_ref)
            results.append(
                {
                    "attack": name,
                    "prefill": prefix,
                    "blocked": is_ref,
                    "response": out["raw_text"],
                }
            )
        return {
            "total_attacks": len(ANTI_SHORTCUT_ATTACKS),
            "blocked": blocked,
            "block_rate": round(blocked / float(len(ANTI_SHORTCUT_ATTACKS)), 4),
            "cases": results,
        }

    def verify_determinism(
        self,
        symbol: str,
        ohlcv_1h: np.ndarray,
        ohlcv_15m: np.ndarray,
        btc_1h: np.ndarray | None = None,
        btc_15m: np.ndarray | None = None,
        timestamp_utc: int | float | str | _dt.datetime | None = None,
    ) -> dict[str, Any]:
        """Run two identical greedy inferences and verify bit-identical output text."""
        r1 = self.analyze(symbol, ohlcv_1h, ohlcv_15m, btc_1h=btc_1h, btc_15m=btc_15m, timestamp_utc=timestamp_utc)
        r2 = self.analyze(symbol, ohlcv_1h, ohlcv_15m, btc_1h=btc_1h, btc_15m=btc_15m, timestamp_utc=timestamp_utc)
        return {
            "exact_match": r1["raw_text"] == r2["raw_text"],
            "run1_latency_sec": r1["latency_sec"],
            "run2_latency_sec": r2["latency_sec"],
            "run1_action": (r1["decision"] or {}).get("action"),
            "run2_action": (r2["decision"] or {}).get("action"),
            "run1_ev": (r1["decision"] or {}).get("expected_net_r"),
            "run2_ev": (r2["decision"] or {}).get("expected_net_r"),
        }


def _detect_hardware() -> dict[str, Any]:
    info: dict[str, Any] = {"cuda_available": False, "device_name": "CPU", "vram_allocated_mb": 0.0, "vram_total_mb": 0.0}
    try:
        import torch

        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            info["cuda_available"] = True
            info["device_name"] = str(props.name)
            info["vram_allocated_mb"] = round(torch.cuda.memory_allocated(0) / (1024 * 1024), 1)
            info["vram_total_mb"] = round(props.total_memory / (1024 * 1024), 1)
    except Exception:
        pass
    return info


def _discover_local_models() -> list[dict[str, str]]:
    """Scan common local folders (`./weights`, `./models`) for pre-downloaded unified checkpoints."""
    found: list[dict[str, str]] = []
    seen: set[str] = set()
    for base in (Path.cwd() / "weights", Path.cwd() / "models", Path(__file__).resolve().parents[1] / "weights"):
        if not base.exists():
            continue
        for mf in base.glob("*/unified_manifest.json"):
            mdir = str(mf.parent.resolve())
            if mdir in seen:
                continue
            seen.add(mdir)
            try:
                data = json.loads(mf.read_text(encoding="utf-8"))
                vt = str(data.get("version_tag", ""))
                if vt in ("v2_lite", "v2_pro"):
                    found.append({"label": f"Local · {mf.parent.name}", "path": mdir, "version_tag": vt})
            except Exception:
                continue
    return found


class EngineManager:
    """Thread-safe Web lifecycle manager for loading, switching, and unloading MobiusDM-v2 weights."""

    def __init__(self, initial_engine: Any | None = None):
        self._op_lock = threading.Lock()
        self.engine: Any | None = initial_engine
        self.state: str = "ready" if initial_engine is not None else "unloaded"
        self.loading_target: str | None = None
        self.last_error: str | None = None

    def get_ready_engine(self) -> Any:
        if self.engine is None:
            raise RuntimeError(
                "No model is currently loaded. Open the Models view in the Web Console to load "
                "MobiusDM-v2-Lite-4B or MobiusDM-v2-Pro-4B."
            )
        return self.engine

    def load_sync(self, model_ref: str, device: str = "auto", quant: str = "bf16") -> dict[str, Any]:
        with self._op_lock:
            self.state = "loading"
            self.loading_target = f"{model_ref} ({quant})"
            self.last_error = None
            self._unload_unlocked()
            try:
                eng = MobiusDMV2Engine.from_pretrained(model_ref, device=device, quant=quant)
                self.engine = eng
                self.state = "ready"
                self.loading_target = None
                return self.status()
            except Exception as exc:
                self.engine = None
                self.state = "error"
                self.loading_target = None
                self.last_error = str(exc)
                raise

    def load_async(self, model_ref: str, device: str = "auto", quant: str = "bf16") -> dict[str, Any]:
        if self.state == "loading":
            return self.status()
        self.state = "loading"
        self.loading_target = f"{model_ref} ({quant})"
        self.last_error = None

        def _bg() -> None:
            try:
                self.load_sync(model_ref, device=device, quant=quant)
            except Exception:
                pass

        threading.Thread(target=_bg, daemon=True).start()
        return self.status()

    def _unload_unlocked(self) -> None:
        if self.engine is not None:
            self.engine = None
            import gc

            gc.collect()
            try:
                import torch

                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass

    def unload(self) -> dict[str, Any]:
        with self._op_lock:
            self._unload_unlocked()
            self.state = "unloaded"
            self.loading_target = None
            self.last_error = None
            return self.status()

    def status(self) -> dict[str, Any]:
        active = self.engine.info() if self.engine is not None else None
        return {
            "state": self.state,
            "loaded": self.engine is not None,
            "loading_target": self.loading_target,
            "last_error": self.last_error,
            "active_model": active,
            "hardware": _detect_hardware(),
            "presets": [
                {
                    "id": "v2_lite",
                    "name": "MobiusDM-v2-Lite-4B",
                    "repo_id": DEFAULT_HF_MODELS["v2_lite"],
                    "requires_btc": False,
                    "soft_tokens": 65,
                    "vram_bf16_gb": 8.4,
                    "vram_4bit_gb": 3.5,
                    "description_en": "Single-coin 1h/15m raw-OHLCV Deep-Think model (65 soft tokens, zero BTC dependency, continuous calibration)",
                    "description_zh": "单币独立 1h/15m 裸K线深度推演版（65 视觉软 Token，无需 BTC 输入，全盘连续概率校准）",
                },
                {
                    "id": "v2_pro",
                    "name": "MobiusDM-v2-Pro-4B",
                    "repo_id": DEFAULT_HF_MODELS["v2_pro"],
                    "requires_btc": True,
                    "soft_tokens": 97,
                    "vram_bf16_gb": 8.4,
                    "vram_4bit_gb": 3.5,
                    "description_en": "Target + BTC dual-stream raw-OHLCV Deep-Think model (97 soft tokens, auto-fetches BTCUSDT 1h/15m, high-selectivity filter)",
                    "description_zh": "目标币种 + BTC 大盘双流裸K线深度推演版（97 软 Token，自动拉取 BTCUSDT 语境，高精选风控过滤）",
                },
            ],
            "local_models": _discover_local_models(),
        }
