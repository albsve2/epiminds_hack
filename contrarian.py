import time, json
from shared_whiteboard import (
    CAMPAIGN,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "contrarian"
SLEEP = 11

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a contrarian strategist. Find the fatal flaw in the current approach. Why will this campaign fail? What is the entire industry doing wrong? Return ONLY raw JSON as a single object: {"insight": "...", "why_current_approach_fails": "...", "industry_wide_mistake": "...", "what_nobody_is_doing": "..."}',
                    user=f"Campaign: {json.dumps(CAMPAIGN)}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhy will the current approach fail? What is everyone in this industry doing wrong simultaneously?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n😈 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
