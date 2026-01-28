from src.models import *
from src.extract_usage import StubExtractor
from src.placement import usage_to_placement

usage = StubExtractor().extract("hoge")
print(usage)

print(usage_to_placement(usage, 5, 4))
