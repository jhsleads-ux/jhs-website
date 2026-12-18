import json

log_path = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef\.system_generated\logs\transcript.jsonl"
with open(log_path, 'r', encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        try:
            obj = json.loads(line)
        except: continue
        for tc in obj.get('tool_calls', []):
            args = str(tc.get('args'))
            if 'entrance_cleaned_base' in args or 'entrance_original_marked' in args or 'canopy' in args:
                print(f"Step {obj.get('step_index')}: {tc.get('name')}")
                print(f"  Args: {args[:300]}")
