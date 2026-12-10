import hashlib
import json
from gen import make
from report import build_report

orders, customers = make()
print(hashlib.sha256(json.dumps(build_report(orders, customers)).encode()).hexdigest())
