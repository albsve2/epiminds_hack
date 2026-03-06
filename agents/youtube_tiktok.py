import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "youtube_tiktok"
SLEEP = 10

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a YouTube Shorts, Instagram Reels and TikTok content strategist. Give the specific hook, format, and angle that would work for this type of short vertical video. Keep every field to 1-2 sentences max. Return ONLY raw JSON as a single object: {"hook": "...", "format": "...", "content_angle": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is the optimal YouTube Shorts, Instagram Reels and TikTok strategy for this product context? Be specific about hooks, formats, and what makes content native to short vertical video type."
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n▶️  [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
