"""Client for a local llama.cpp server running VisionPsy2-850M GGUF.

llama-server exposes an OpenAI-compatible /v1/chat/completions endpoint;
with --mmproj it accepts image_url data URIs. Everything stays on
127.0.0.1: the receipt photo never leaves the device.
"""
import base64
import json
import os
import time
import urllib.request

from parse import extract_json, normalise, validate
from prompt import PROMPT, RETRY_PROMPT

SERVER = os.environ.get("VISIONPSY_SERVER", "http://127.0.0.1:8080")


def _chat(image_bytes, mime, prompt, timeout=300):
    b64 = base64.b64encode(image_bytes).decode()
    body = {
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url",
                 "image_url": {"url": f"data:{mime};base64,{b64}"}},
                {"type": "text", "text": prompt},
            ],
        }],
        "temperature": 0,
        "max_tokens": 1024,
    }
    req = urllib.request.Request(
        SERVER + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    return data["choices"][0]["message"]["content"]


def extract_receipt(image_bytes, mime="image/png"):
    """Run VisionPsy2 on a receipt image. Returns result dict with the raw
    model answer kept verbatim (judges and users can audit every number)."""
    t0 = time.time()
    raw_text = _chat(image_bytes, mime, PROMPT)
    receipt = normalise(extract_json(raw_text))
    retried = False
    if receipt is None:
        retried = True
        raw_text = _chat(image_bytes, mime, PROMPT + "\n" + RETRY_PROMPT)
        receipt = normalise(extract_json(raw_text))
    return {
        "receipt": receipt,
        "flags": validate(receipt),
        "raw_model_answer": raw_text,
        "retried": retried,
        "latency_s": round(time.time() - t0, 2),
        "model": "qvac/VisionPsy2-850M-GGUF (llama.cpp, local)",
    }
