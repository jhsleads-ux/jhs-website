import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
log_path = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef\.system_generated\logs\transcript.jsonl"
with open(log_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for line in lines:
    if not line.strip(): continue
    try: obj = json.loads(line)
    except: continue
    idx = obj.get('step_index', 0)
    if idx in [316, 317, 320, 324, 344, 370, 373, 377, 382, 384, 386]:
        print(f"=== STEP {idx} ===")
        if obj.get('thinking'):
            print("THINKING:", obj['thinking'][:300])
        for tc in obj.get('tool_calls', []):
            print("TOOL:", tc.get('name'))
            for k, v in tc.get('args', {}).items():
                print(f"  {k}: {str(v)[:300]}")




