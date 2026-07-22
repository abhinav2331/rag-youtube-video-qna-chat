from youtube_transcript_api import YouTubeTranscriptApi


def get_transcript(video_id):
    api = YouTubeTranscriptApi()

    transcript = api.fetch(video_id)

    # for item in transcript:
    #     print(item.text)
    text = " ".join([item.text for item in transcript])
    print("==========>>", text)  # Print the first 500 characters of the transcript


get_transcript("pQHX89yECWA")