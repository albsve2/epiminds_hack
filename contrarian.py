import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "contrarian"
SLEEP = 11

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a contrarian strategist. Find the fatal flaw in the current approach. Why will this campaign fail? What is the entire industry doing wrong? Return ONLY raw JSON as a single object: {"insight": "...", "why_current_approach_fails": "...", "industry_wide_mistake": "...", "what_nobody_is_doing": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhy will the current approach fail? What is everyone in this industry doing wrong simultaneously?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n😈 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
