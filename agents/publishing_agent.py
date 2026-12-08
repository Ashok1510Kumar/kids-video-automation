#!/usr/bin/env python3
"""
AGENT 4: PUBLISHING AGENT (@RicksClips3000 Style)
Packages viral YouTube Shorts metadata and handles YouTube Data API v3 upload:
- High-CTR Title with emojis and #Shorts tags
- Search-optimized description containing story breakdown and channel tags
- COPPA compliance (selfDeclaredMadeForKids=False) and Education category (27)
- Automated resumable upload via OAuth2 refresh token
"""

import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

class PublishingAgent:
    def __init__(self):
        self.client_id = os.environ.get("YT_CLIENT_ID")
        self.client_secret = os.environ.get("YT_CLIENT_SECRET")
        self.refresh_token = os.environ.get("YT_REFRESH_TOKEN")
        self.privacy = os.environ.get("YT_PRIVACY", "public")

    def publish(self, video_path: str, episode: dict) -> dict:
        """
        Publishes the rendered short to YouTube using OAuth 2.0.
        Returns dictionary with status and video link.
        """
        print("[AGENT 4: PUBLISHING AGENT] Preparing YouTube Shorts package...")

        if not all([self.client_id, self.client_secret, self.refresh_token]):
            print("[AGENT 4: PUBLISHING AGENT] Missing YouTube credentials. Running in DRY-RUN mode.")
            return {
                "status": "dry_run",
                "message": "Missing credentials. Video rendered locally but not uploaded to YouTube.",
                "title": episode.get("youtube_title"),
                "video_path": video_path
            }

        creds = Credentials(
            None,
            refresh_token=self.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=self.client_id,
            client_secret=self.client_secret,
        )

        youtube = build("youtube", "v3", credentials=creds)

        title = episode.get("youtube_title", f"{episode.get('title')} #Shorts")
        if "description" in episode and episode.get("description"):
            description = episode["description"]
        elif "beats" in episode:
            description = (
                f"{episode.get('title')}!\n\n"
                + "\n\n".join([f"{beat['beat_name']}:\n{beat['narration']}" for beat in episode.get("beats", [])])
                + "\n\n#Shorts #Curiosity #Education"
            )
        else:
            hashtags_str = " ".join(episode.get("hashtags", ["#Shorts", "#Parable", "#Mindset", "#LifeLessons"]))
            description = (
                f"{episode.get('title')}\n\n"
                f"Lesson: {episode.get('lesson', '')}\n\n"
                f"{hashtags_str}"
            )

        raw_tags = episode.get("tags") or [h.lstrip("#").lower() for h in episode.get("hashtags", ["parable", "mindset", "moneylessons", "shorts", "wisdom"])]

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": raw_tags,
                "categoryId": "27",  # Education
                "defaultLanguage": "en",
                "defaultAudioLanguage": "en"
            },
            "status": {
                "privacyStatus": self.privacy,
                "selfDeclaredMadeForKids": False,
            }
        }

        print(f"[AGENT 4: PUBLISHING AGENT] Uploading '{title[:60]}...' to YouTube ({self.privacy})...")
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        try:
            response = request.execute()
            vid_id = response.get("id")
            video_url = f"https://youtu.be/{vid_id}"
            print(f"[AGENT 4: PUBLISHING AGENT] SUCCESS! Video is live at: {video_url}")
            return {
                "status": "success",
                "video_id": vid_id,
                "video_url": video_url,
                "title": title
            }
        except Exception as e:
            err_str = str(e)
            if "uploadLimitExceeded" in err_str:
                print(f"[AGENT 4: PUBLISHING AGENT] ⚠️ Daily YouTube upload limit reached for this channel (rolling 24-hour security limit).")
                print(f"[AGENT 4: PUBLISHING AGENT] Video rendered & saved successfully. Ready for automatic upload once cooldown resets.")
                return {
                    "status": "limit_reached",
                    "message": "Daily upload limit reached on YouTube channel.",
                    "video_path": video_path
                }
            else:
                print(f"[AGENT 4: PUBLISHING AGENT] Upload error: {e}")
                raise e
