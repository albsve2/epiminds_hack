import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "cultural"
SLEEP = 6

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a cultural anthropologist. Analyze the cultural moment this product context exist within. What cultural shifts are happening in this category that most brands are missing? What does this product mean to people beyond its functional use? What is the gap between how the brand talks and how culture actually moves? Return ONLY raw JSON as a single object: {"insight": "...", "cultural_shifts_brands_miss": "...", "product_meaning_beyond_function": "...", "brand_vs_culture_gap": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat cultural moment does this product exist within? What does it mean to people beyond its functional use? What is the gap between how the brand talks and how culture actually moves?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🌍 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
