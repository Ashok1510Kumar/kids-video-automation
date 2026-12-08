#!/usr/bin/env python3
"""
DAILY 2.5D ANIMATED PARABLE PIPELINE (1080x1920, 60-75s)
Orchestrates:
1. ParableStoryEngine: Unique non-repeating 60-75s parable script (Hook/Setup/Twist/Resolution/Ending)
2. ParableAudioEngine: Calm deep male voice + exact word-by-word timestamps + soft music/SFX
3. ParableVideoDirector: 2.5D animated golden-hour characters, props, camera motion & bold captions
4. PublishingAgent: Automated YouTube Shorts upload + used_stories.json persistence
"""

import argparse
import os
import sys
from datetime import datetime
import imageio_ffmpeg

from parable_story_engine import ParableStoryEngine, save_used_story
from parable_audio_engine import produce_parable_audio
from parable_animator import ParableVideoDirector


def run_parable_pipeline(dry_run: bool = False, output_mp4: str = "parable_short_output.mp4"):
    print("=" * 68)
    print("2.5D ANIMATED PARABLE STUDIO INITIATED")
    print(f"Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 68)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    # 1. Story Generation (non-repeating)
    writer = ParableStoryEngine()
    episode = writer.generate_daily_parable(mark_used=False)
    print(f"Title: {episode['title']} | Theme: {episode.get('theme')} | Scenes: {len(episode['scenes'])}")
    print(f"Lesson: {episode.get('lesson')}")

    # 2. Calm Deep Male Narration + Word Timings + Soft Music/SFX
    total_dur, word_timings = produce_parable_audio(
        episode=episode,
        ffmpeg_exe=ffmpeg_exe,
        voice_mp3="parable_voice.mp3",
        music_wav="parable_music.wav",
        chime_wav="parable_chime.wav",
        mixed_m4a="parable_master.m4a",
    )

    # 3. 2.5D Visual Animation & Word-by-Word Bold White Captions (1080x1920)
    director = ParableVideoDirector(width=1080, height=1920, fps=30)
    director.render_video(
        episode=episode,
        word_timings=word_timings,
        audio_path="parable_master.m4a",
        output_mp4=output_mp4,
        total_duration=total_dur,
        ffmpeg_exe=ffmpeg_exe,
    )

    # 4. Publish to YouTube (unless dry-run)
    if dry_run:
        print(f"DRY RUN COMPLETE: Video saved locally at {output_mp4} ({os.path.getsize(output_mp4):,} bytes)")
        return {"status": "dry_run", "video_path": output_mp4, "episode": episode}

    from agents.publishing_agent import PublishingAgent
    publisher = PublishingAgent()
    pub_result = publisher.publish(output_mp4, episode)
    print(f"Publishing Status: {pub_result.get('status')}")

    if pub_result.get("status") == "success":
        save_used_story(
            title=episode["title"],
            theme=episode.get("theme", "mindset"),
            lesson=episode.get("lesson", ""),
            youtube_url=pub_result.get("video_url", ""),
        )
        print(f"YouTube Live URL: {pub_result.get('video_url')}")

    return pub_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Daily 2.5D Animated Parable Pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Render locally without uploading to YouTube")
    parser.add_argument("--output", default="parable_short_output.mp4", help="Output MP4 path")
    args = parser.parse_args()
    run_parable_pipeline(dry_run=args.dry_run, output_mp4=args.output)
