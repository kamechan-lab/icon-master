from __future__ import annotations
import json
import os
import re
import base64
from typing import Any, Dict
from .models import UsageList

LLM_SYSTEM_PROMPT = """You are a strict information extraction engine.
Extract app usage rows from an iOS Screen Time screenshot.
Return ONLY JSON with schema:
{"items":[{"app_name":"...","duration":"...","rank":1}, ...]}
Rules:
- Include ONLY actual apps (exclude categories like "Social", "Entertainment", etc.).
- rank must start at 1 and be contiguous (1..N).
- No extra keys. No markdown. No commentary.
"""

def _extract_json_object(text: str) -> Dict[str, Any]:
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in LLM output.")
    return json.loads(m.group(0))

class UsageExtractor:
    def extract(self, image_path: str) -> UsageList:
        raise NotImplementedError

class StubExtractor(UsageExtractor):
    def extract(self, image_path: str) -> UsageList:
        dummy = {
            "items": [
                {"app_name": "YouTube", "duration": "1h 20m", "rank": 1},
                {"app_name": "X", "duration": "45m", "rank": 2},
                {"app_name": "Slack", "duration": "30m", "rank": 3},
                {"app_name": "Chrome", "duration": "25m", "rank": 4},
            ]
        }
        return UsageList(**dummy)

class OpenAIVisionExtractor(UsageExtractor):
    """
    Template implementation.
    Set env OPENAI_API_KEY. Model is configurable.
    """
    def __init__(self, model: str = "gpt-4.1-mini"):
        self.model = model
        try:
            from openai import OpenAI  # type: ignore
        except Exception as e:
            raise RuntimeError("Install openai: pip install openai") from e
        self._client = OpenAI()

    def encode_image(self, image_path):
        """ローカル画像をBase64に変換する"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def extract(self, image_path: str) -> UsageList:
        if not os.path.exists(image_path):
            raise FileNotFoundError(image_path)

        base64_image = self.encode_image(image_path)

        resp = self._client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": [{"type": "input_text", "text": LLM_SYSTEM_PROMPT}],
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": "Extract the app usage list from this screenshot."},
                        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}",},
                    ],
                },
            ],
        )
        data = _extract_json_object(resp.output_text)
        print(data)
        return UsageList(**data)
