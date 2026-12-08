import os
import json
import requests

key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_FLOW_ID") or ""
print("Has key:", bool(key), "len:", len(key))
if not key:
    raise SystemExit(1)

r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={key}", timeout=15)
print("List models status:", r.status_code)
if r.status_code == 200:
    models = r.json().get("models", [])
    print(f"Found {len(models)} models:")
    for m in models:
        name = m.get("name", "")
        methods = m.get("supportedGenerationMethods", [])
        if any(k in name.lower() for k in ["flash", "pro", "imagen", "veo", "image", "2.0", "2.5"]):
            print(f"  {name} -> {methods}")

# Test image generation endpoints
for m in ["gemini-2.0-flash-exp-image-generation", "gemini-2.5-flash-image"]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": "stylized 2.5D cartoon illustration of a golden hour cobblestone village, no text"}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }
    res = requests.post(url, json=payload, timeout=30)
    print(f"Image test {m}: {res.status_code}")
    if res.status_code != 200:
        print(" ", res.text[:220])
    else:
        parts = res.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
        print("  parts:", [list(p.keys()) for p in parts])

for m in ["imagen-3.0-generate-002", "imagen-4.0-generate-001"]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:predict?key={key}"
    payload = {"instances": [{"prompt": "stylized 2.5D cartoon cobblestone village"}], "parameters": {"sampleCount": 1}}
    res = requests.post(url, json=payload, timeout=30)
    print(f"Imagen test {m}: {res.status_code}")
    if res.status_code != 200:
        print(" ", res.text[:220])
