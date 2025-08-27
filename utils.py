import json
from typing import List




def load_json_file(path: str, default):
try:
with open(path, 'r', encoding='utf-8') as f:
return json.load(f)
except Exception:
return default




def save_json_file(path: str, data):
with open(path, 'w', encoding='utf-8') as f:
json.dump(data, f, ensure_ascii=False, indent=2)




def is_user_whitelisted(user_id: int, whitelist: List[int]) -> bool:
return user_id in whitelist
