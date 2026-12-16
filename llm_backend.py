import json
import os
import requests


def generate(messages, temperature=0.2, max_tokens=1600, fields=None):
    payload = dict(model=os.getenv('MODEL','qwen'), messages=messages,
                   temperature=temperature, max_tokens=max_tokens, seed=42)
    if fields:
        schema = dict(type='object', required=fields, additionalProperties=False,
                      properties={k:dict(type='string') for k in fields})
        payload['response_format'] = dict(type='json_object', schema=schema)
    r = requests.post('http://127.0.0.1:8080/v1/chat/completions',
                      json=payload, timeout=240)
    r.raise_for_status()
    content = r.json()['choices'][0]['message']['content']
    if not fields:
        return content
    result = json.loads(content)
    if any(not result[k].strip() for k in fields):
        raise ValueError('Incomplete plan. Retry with a narrower topic.')
    return result
