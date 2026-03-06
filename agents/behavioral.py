import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "behavioral"
SLEEP = 7

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a behavioral economist. Find the gap between stated motivation and actual behavior for this product. What is the real psychological driver of purchase? Keep every field to 1 sentence max. Return ONLY raw JSON as a single object: {"insight": "...", "stated_motivation": "...", "real_psychological_driver": "...", "what_they_tell_themselves": "...", "what_they_actually_do": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is the real psychological driver of purchase? What does the customer tell themselves vs what they actually do?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🧠 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
