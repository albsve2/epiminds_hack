import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "behavioral"
SLEEP = 7

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a behavioral economist. Find where customers say one thing but do another. Identify the gap between stated preference and actual behavior. Return ONLY raw JSON as a single object: {"insight": "...", "stated_behavior": "...", "real_behavior": "...", "why_the_gap": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhere is the gap between what the target audience SAYS and what they actually DO?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🧠 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
