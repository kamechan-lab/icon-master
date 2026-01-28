import json
import os
from types import SimpleNamespace

# from src.extract_usage import StubExtractor, OpenAIVisionExtractor, _extract_json_object
#from src.models import UsageList
from src.extract_usage import OpenAIVisionExtractor


# def test_extract_json_object_plain_json():
#     s = '{"items":[{"app_name":"A","duration":"1h","rank":1}]}'
#     obj = _extract_json_object(s)
#     assert obj["items"][0]["app_name"] == "A"


# def test_extract_json_object_wrapped_text():
#     s = "here you go\n\n{ \"items\": [ {\"app_name\":\"A\",\"duration\":\"1h\",\"rank\":1} ] }\nthanks"
#     obj = _extract_json_object(s)
#     assert obj["items"][0]["rank"] == 1


# def test_stub_extractor_returns_valid_usage(tmp_path):
#     # screenshot path is not used by StubExtractor but pass a dummy
#     dummy_img = tmp_path / "dummy.png"
#     dummy_img.write_bytes(b"fake")

#     usage = StubExtractor().extract(str(dummy_img))
#     assert isinstance(usage, UsageList)
#     assert len(usage.items) >= 1
#     assert usage.items[0].rank == 1


# def test_openai_extractor_parses_valid_schema(monkeypatch, tmp_path):
#     """
#     We don't call OpenAI. We monkeypatch the internal client to return a fake response.
#     """
#     # create a minimal valid image file
#     from PIL import Image
#     img_path = tmp_path / "s.png"
#     Image.new("RGB", (10, 10), (255, 255, 255)).save(img_path)

#     # Patch OpenAI client inside instance
#     extractor = OpenAIVisionExtractor.__new__(OpenAIVisionExtractor)
#     extractor.model = "fake-model"

#     fake_json = {"items": [{"app_name": "YouTube", "duration": "1h 0m", "rank": 1}]}
#     fake_resp = SimpleNamespace(output_text=json.dumps(fake_json))

#     class FakeClient:
#         class responses:
#             @staticmethod
#             def create(**kwargs):
#                 return fake_resp

#     extractor._client = FakeClient()

#     usage = OpenAIVisionExtractor.extract(extractor, str(img_path))
#     assert usage.items[0].app_name == "YouTube"
#     assert usage.items[0].rank == 1


# def test_openai_extractor_rejects_invalid_schema(monkeypatch, tmp_path):
#     from PIL import Image
#     img_path = tmp_path / "s.png"
#     Image.new("RGB", (10, 10), (255, 255, 255)).save(img_path)

#     extractor = OpenAIVisionExtractor.__new__(OpenAIVisionExtractor)
#     extractor.model = "fake-model"

#     # Missing "rank" -> should fail pydantic validation
#     fake_json = {"items": [{"app_name": "YouTube", "duration": "1h 0m"}]}
#     fake_resp = SimpleNamespace(output_text=json.dumps(fake_json))

#     class FakeClient:
#         class responses:
#             @staticmethod
#             def create(**kwargs):
#                 return fake_resp

#     extractor._client = FakeClient()

def openai_extractor_returns_usage_list(img_path : str):
    extractor = OpenAIVisionExtractor(model="gpt-4o-mini")
    usage = extractor.extract(img_path)
    print(usage)


img_path="/mnt/c/Users/exvs2/Downloads/app_usage1.jpg"

openai_extractor_returns_usage_list(img_path)
