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
                    system='You are a YouTube and TikTok content strategist. Give the specific hook, format, and angle that would work on each platform for this product. Keep every field to 1 sentence max. Return ONLY raw JSON as a single object: {"insight": "...", "tiktok_strategy": "...", "youtube_strategy": "...", "hook_recommendation": "...", "content_angle": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is the optimal YouTube and TikTok strategy for this product context? Be specific about hooks, formats, and what makes content native to each platform."
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n▶️  [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
