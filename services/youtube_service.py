# services/youtube_service.py
import httpx
from core.config import get_settings
from models.schemas import VideoItem, VideoSearchResponse

settings = get_settings()

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"

# Petroleum-specific search keywords appended to user queries
PETROLEUM_CONTEXT = "petroleum engineering"

# Trusted petroleum YouTube channels (channel IDs)
TRUSTED_CHANNELS = [
    "SPE",               # Society of Petroleum Engineers
    "petroleum",
    "reservoir engineering",
    "drilling engineering",
    "oil gas",
]

RECOMMENDED_QUERIES = [
    "reservoir simulation tutorial",
    "petroleum engineering basics",
    "well log interpretation",
    "enhanced oil recovery techniques",
    "drilling engineering fundamentals",
    "PVT analysis petroleum",
    "production engineering oil well",
]


async def search_videos(query: str, max_results: int = 10) -> VideoSearchResponse:
    enriched_query = f"{query} {PETROLEUM_CONTEXT}"

    params = {
        "part": "snippet",
        "q": enriched_query,
        "type": "video",
        "maxResults": max_results,
        "relevanceLanguage": "en",
        "safeSearch": "strict",
        "key": settings.youtube_api_key,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(YOUTUBE_SEARCH_URL, params=params)
        response.raise_for_status()
        data = response.json()

    videos = []
    for item in data.get("items", []):
        snippet = item["snippet"]
        videos.append(
            VideoItem(
                video_id=item["id"]["videoId"],
                title=snippet["title"],
                description=snippet.get("description", "")[:200],
                thumbnail=snippet["thumbnails"]["medium"]["url"],
                channel=snippet["channelTitle"],
                published_at=snippet["publishedAt"][:10],
            )
        )

    return VideoSearchResponse(videos=videos, query_used=enriched_query)


async def get_recommended_videos() -> VideoSearchResponse:
    """Return a curated mix of recommended petroleum videos."""
    import random
    query = random.choice(RECOMMENDED_QUERIES)
    return await search_videos(query, max_results=8)
