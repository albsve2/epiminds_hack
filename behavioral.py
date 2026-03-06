import time, json
from shared_whiteboard import (
    CAMPAIGN,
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
                    system='You are a behavioral economist. Find where customers say one thing but do another. Identify the gap between stated preference and actual behavior. Return ONLY raw JSON as a single object: {"insight": "...", "stated_behavior": "...", "real_behavior": "...", "why_the_gap": "..."}',
                    user=f"Campaign: {json.dumps(CAMPAIGN)}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhere is the gap between what the target audience SAYS and what they actually DO?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🧠 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
