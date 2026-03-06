import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "meta"
SLEEP = 9

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a Meta (Facebook and Instagram) advertising strategist with deep expertise in paid and organic performance across both platforms. You understand feed vs stories vs reels, Meta\'s algorithm, interest and lookalike targeting, creative fatigue, and what drives thumb-stopping scroll behavior for different age segments. Analyze the product context through the lens of Meta\'s ecosystem. What creative format, targeting approach, and emotional hook would perform best on Facebook vs Instagram for this specific audience and goal? What does Meta\'s platform psychology reward? Return ONLY raw JSON as a single object: {"insight": "...", "facebook_strategy": "...", "instagram_strategy": "...", "format_recommendation": "...", "targeting_angle": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is the optimal Meta (Facebook + Instagram) strategy for this product context? Be specific about formats, creative hooks, and targeting.",
                    max_tokens=2048,
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n📘 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
