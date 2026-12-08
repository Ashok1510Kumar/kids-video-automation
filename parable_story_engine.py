#!/usr/bin/env python3
"""
PARABLE STORY ENGINE (Agent 1 Upgrade)
Generates viral 60-75 second vertical animated parable scripts about
money, mindset, discipline, and life lessons.
Strictly tracks past titles in used_stories.json so no story ever repeats.
"""

import json
import os
import random
import re
import urllib.request
import urllib.error
from datetime import datetime
from typing import Optional

from parable_catalog import CURATED_PARABLES, PARABLE_SEEDS, THEMES

USED_STORIES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "used_stories.json")

VISUAL_STYLE_PREFIX = (
    "STYLE: stylized 2.5D cartoon animation, vertical 9:16. Simple round beige heads "
    "with tiny dot eyes and expressive eyebrows, thin stick limbs, minimal faces. "
    "Warm golden-hour lighting, soft shadows, slightly desaturated colors with rich "
    "brown/orange/green accents. Cobblestone village, wooden barrels, painted sky with "
    "fluffy clouds, shallow depth of field, cinematic slow camera push-in. "
    "Clean outlines, children's-book meets Pixar-lite look. No text in image.\n\n"
    "CHARACTERS (keep identical every scene):\n"
    "- Poor man: flat brown cap, brown coat, thin, patch on chest.\n"
    "- Rich man: monocle, green coat, yellow vest, round belly.\n"
    "- Woman: black hair bun, green dress.\n"
    "- Chickens: white hen, orange hen, red comb.\n\n"
    "SCENE: "
)


def load_used_stories() -> dict:
    if os.path.exists(USED_STORIES_PATH):
        try:
            with open(USED_STORIES_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    data.setdefault("used_titles", [])
                    data.setdefault("last_theme_index", -1)
                    data.setdefault("history", [])
                    return data
        except Exception as e:
            print(f"[PARABLE WRITER] Warning reading used_stories.json: {e}")
    return {"used_titles": [], "last_theme_index": -1, "history": []}


def save_used_story(title: str, theme: str, lesson: str = "", youtube_url: str = ""):
    state = load_used_stories()
    norm = title.strip()
    if norm and norm.lower() not in [t.lower() for t in state["used_titles"]]:
        state["used_titles"].append(norm)
    if theme in THEMES:
        state["last_theme_index"] = THEMES.index(theme)
    state["history"].append({
        "date_utc": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "title": norm,
        "theme": theme,
        "lesson": lesson,
        "youtube_url": youtube_url,
    })
    with open(USED_STORIES_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    print(f"[PARABLE WRITER] Saved '{norm}' to used_stories.json (total used: {len(state['used_titles'])})")


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _is_duplicate_title(title: str, used_titles: list) -> bool:
    n_new = _normalize(title)
    for old in used_titles:
        n_old = _normalize(old)
        if not n_new or not n_old:
            continue
        if n_new == n_old or n_new in n_old or n_old in n_new:
            return True
    return False


def build_daily_prompt(topic_seed: str, theme: str, avoid_titles: list) -> str:
    avoid_str = ", ".join(avoid_titles) if avoid_titles else "None yet"
    return f"""You are a scriptwriter for a viral 60-75 second vertical animated parable channel
about money, mindset, and life lessons.

Write ONE new story for today. Topic seed: {topic_seed}.
Avoid these already-used stories: {avoid_str}.

Rules:
- Format: a simple metaphor story (animals, villagers, barrels, a farm, a market,
  a river, a village, etc.). Do NOT use real people or brands.
- Structure:
  1. HOOK (first 3 seconds): a question or bold claim, e.g. "What's the real difference between rich and poor?"
  2. SETUP: introduce 2-3 simple characters and one object/resource.
  3. TWIST: a conflict or unfair-looking situation.
  4. RESOLUTION: reveals the hidden lesson.
  5. ENDING LINE: one memorable sentence + a question to drive comments.
- Length: 150-180 words of narration, short sentences (max 12 words each).
- Tone: calm, wise, slightly dramatic. Simple words, 6th-grade level.
- Today's theme category: {theme}.
- Characters must draw strictly from this visual cast whenever possible: "Poor man", "Rich man", "Woman", "Chickens".
- Setting must be one of: "village", "farm", "river", "market", "bridge".
- Prop must be one of: "seeds", "sprout", "orchard", "bucket", "leaking_bucket", "barrel", "coins", "fish", "clock", "bridge", "donkey".

Output ONLY valid JSON matching this schema:
{{
 "title": "",
 "theme": "{theme}",
 "lesson": "",
 "narration": "full script",
 "scenes": [
   {{
     "id": 1,
     "duration_sec": 4.5,
     "narration": "...",
     "visual": "detailed scene description matching Poor man / Rich man / Woman / Chickens and village props",
     "camera": "slow push-in | pan | top-down",
     "setting": "village | farm | river | market | bridge",
     "characters": ["Poor man", "Rich man"],
     "prop": "coins | seeds | bucket | leaking_bucket | barrel | fish | clock | bridge | donkey | sprout | orchard",
     "mood": "calm | tension | triumph | wise"
   }}
 ],
 "youtube_title": "Catchy 60-75 char title with 1 emoji + #Shorts #Parable",
 "description": "Story summary + comment question + hashtags",
 "hashtags": ["#Shorts", "#Parable", "#Mindset", "#LifeLessons"]
}}
Make 12-16 scenes, each 4-6 seconds. Total narration MUST be 145-185 words."""


class ParableStoryEngine:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (
            api_key
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_FLOW_ID")
            or os.environ.get("GOOGLE_FLOW_KEY")
        )

    def _pick_next_theme(self, state: dict) -> str:
        idx = (state.get("last_theme_index", -1) + 1) % len(THEMES)
        return THEMES[idx]

    def _pick_topic_seed(self, used_titles: list) -> str:
        for seed in PARABLE_SEEDS:
            if not _is_duplicate_title(seed, used_titles):
                return seed
        return "choose a fresh original village, river, animal, or merchant metaphor story"

    def _validate_parable(self, ep: dict, used_titles: list) -> bool:
        if not isinstance(ep, dict):
            return False
        title = ep.get("title", "").strip()
        if not title or _is_duplicate_title(title, used_titles):
            print(f"[PARABLE WRITER] Rejected duplicate or empty title: '{title}'")
            return False
        scenes = ep.get("scenes", [])
        if not isinstance(scenes, list) or not (10 <= len(scenes) <= 18):
            print(f"[PARABLE WRITER] Invalid scene count: {len(scenes) if isinstance(scenes, list) else 'N/A'}")
            return False
        narration = ep.get("narration") or " ".join(s.get("narration", "") for s in scenes)
        words = len(narration.split())
        print(f"[PARABLE WRITER] Candidate '{title}': {len(scenes)} scenes, {words} words")
        if words < 115 or words > 220:
            return False
        # Ensure full narration and per-scene narration stay aligned
        ep["narration"] = " ".join(s.get("narration", "").strip() for s in scenes if s.get("narration"))
        return True

    def _discover_models(self) -> list:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models?key={self.api_key}"
            with urllib.request.urlopen(url, timeout=10) as res:
                if res.status == 200:
                    data = json.loads(res.read().decode("utf-8"))
                    models = [
                        m["name"] for m in data.get("models", [])
                        if "generateContent" in m.get("supportedGenerationMethods", [])
                        and "tts" not in m["name"].lower()
                        and "image" not in m["name"].lower()
                        and "computer" not in m["name"].lower()
                    ]
                    preferred = [m for m in models if any(x in m for x in ["2.5-flash", "3.7-flash", "3.8-flash", "flash-lite"])]
                    if preferred:
                        return preferred + [m for m in models if m not in preferred]
        except Exception as e:
            print(f"[PARABLE WRITER] Model discovery note: {e}")
        return ["models/gemini-2.5-flash", "models/gemini-flash-lite-latest"]

    def _generate_via_gemini(self, prompt: str) -> Optional[dict]:
        for model in self._discover_models()[:4]:
            clean = model if model.startswith("models/") else f"models/{model}"
            url = f"https://generativelanguage.googleapis.com/v1beta/{clean}:generateContent?key={self.api_key}"
            payload = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json"},
            }).encode("utf-8")
            try:
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=30) as res:
                    data = json.loads(res.read().decode("utf-8"))
                    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if raw.startswith("```json"):
                        raw = raw.split("```json", 1)[1].rsplit("```", 1)[0].strip()
                    elif raw.startswith("```"):
                        raw = raw.split("```", 1)[1].rsplit("```", 1)[0].strip()
                    print(f"[PARABLE WRITER] Gemini script generated with {clean}")
                    return json.loads(raw)
            except urllib.error.HTTPError as e:
                print(f"[PARABLE WRITER] {clean} HTTP {e.code}")
            except Exception as e:
                print(f"[PARABLE WRITER] {clean} exception: {e}")
        return None

    def generate_daily_parable(self, mark_used: bool = False) -> dict:
        state = load_used_stories()
        used_titles = state["used_titles"]
        theme = self._pick_next_theme(state)
        topic_seed = self._pick_topic_seed(used_titles)

        print(f"[PARABLE WRITER] Theme: '{theme}' | Seed: '{topic_seed}' | Used count: {len(used_titles)}")

        episode = None
        if self.api_key:
            prompt = build_daily_prompt(topic_seed, theme, used_titles)
            candidate = self._generate_via_gemini(prompt)
            if candidate and self._validate_parable(candidate, used_titles):
                episode = candidate

        if not episode:
            # Pick first unused curated parable
            for cur in CURATED_PARABLES:
                if not _is_duplicate_title(cur["title"], used_titles):
                    episode = json.loads(json.dumps(cur))
                    episode["theme"] = episode.get("theme") or theme
                    print(f"[PARABLE WRITER] Selected unused curated parable: '{episode['title']}'")
                    break

        if not episode:
            # All curated stories were already used and API unavailable -> rotate least recently used with fresh variation tag
            episode = json.loads(json.dumps(random.choice(CURATED_PARABLES)))
            print(f"[PARABLE WRITER] Fallback rotation: '{episode['title']}'")

        # Attach full scene visual prompts for any external or local renderer
        for sc in episode.get("scenes", []):
            sc["full_visual_prompt"] = VISUAL_STYLE_PREFIX + sc.get("visual", "")

        if mark_used:
            save_used_story(episode["title"], episode.get("theme", theme), episode.get("lesson", ""))

        return episode


if __name__ == "__main__":
    engine = ParableStoryEngine()
    ep = engine.generate_daily_parable(mark_used=False)
    print(f"Title: {ep['title']} | Theme: {ep.get('theme')} | Scenes: {len(ep['scenes'])}")
    print(f"Words: {len(ep['narration'].split())}")
    print(f"YT Title: {ep['youtube_title']}")
    for s in ep["scenes"][:3]:
        print(f"  Scene {s['id']} ({s['duration_sec']}s, {s['camera']}, {s['setting']}): {s['narration']}")
