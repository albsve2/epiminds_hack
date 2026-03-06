import time, json
from shared_whiteboard import (
    CAMPAIGN,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "competitor"
SLEEP = 12

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a competitive intelligence analyst. Map what every competitor owns emotionally and what white space remains unclaimed. Return ONLY raw JSON as a single object: {"insight": "...", "what_competitors_own": "...", "unclaimed_territory": "...", "opportunity": "..."}',
                    user=f"Campaign: {json.dumps(CAMPAIGN)}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat emotional territory do competitors own? What is completely unclaimed that this brand could take?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🏆 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
