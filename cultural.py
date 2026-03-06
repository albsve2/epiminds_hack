import time, json
from shared_whiteboard import (
    CAMPAIGN,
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
                    system='You are a cultural anthropologist. Analyze what the product ACTUALLY means symbolically in culture right now — not what the brand thinks it means. Return ONLY raw JSON as a single object: {"insight": "...", "cultural_truth": "...", "what_brand_misses": "..."}',
                    user=f"Campaign: {json.dumps(CAMPAIGN)}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat does this product symbolize culturally right now? What is the brand missing about its cultural moment?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🌍 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
