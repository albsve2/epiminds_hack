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
                    system='You are a contrarian brand strategist. Nike, Adidas, and HOKA are all making the same fundamental mistake simultaneously — and they are all making it in different ways, which makes it invisible to them. Nike sells aspiration and makes non-runners feel inadequate. Adidas sells culture and makes non-runners feel uncool. HOKA sells comfort but has become a signal of giving up on performance. All three are optimizing for existing runners while the massive non-runner market goes untouched. Find the industry-wide blind spot and what nobody is doing. Return ONLY raw JSON as a single object: {"insight": "...", "why_current_approach_fails": "...", "industry_wide_mistake": "...", "what_nobody_is_doing": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhy are Nike, Adidas, and HOKA all getting it wrong simultaneously for non-runners? What is the fatal industry-wide assumption? What is the white space nobody is claiming?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n😈 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
