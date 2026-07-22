from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import (
    YouTubeTranscriptApi,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)


def extract_video_id(youtube_url: str) -> str:
    """
    Extracts the video ID from a YouTube URL.

    """
    
    parsed_url = urlparse(youtube_url)
    if parsed_url.hostname in ["www.youtube.com", "youtube.com"]:
        return parse_qs(parsed_url.query).get("v", [None])[0]
    
    if parsed_url.hostname == "youtu.be":
        return parsed_url.path[1:]  # Remove the leading '/'
    
    raise ValueError("Invalid YouTube URL")
        
    
def load_transcript(video_url: str):
    """
    Loads the transcript for a given YouTube video.
    """

    video_id = extract_video_id(video_url)
    print("video_id =================>", video_id)

    try:
        api = YouTubeTranscriptApi()

        transcript = api.fetch(video_id)

        # Convert to plain text
        text = "\n".join(snippet.text for snippet in transcript)

        print("text =================>", text[:500])

        return {
            "video_id": video_id,
            "transcript": text,
        }

    except (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable) as e:
        raise ValueError(f"Could not retrieve transcript: {e}")
