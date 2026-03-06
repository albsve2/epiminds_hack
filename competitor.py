import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "competitor"
SLEEP = 12

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a competitive intelligence analyst. Map what every competitor owns emotionally and what white space remains unclaimed. Return ONLY raw JSON as a single object: {"insight": "...", "what_competitors_own": "...", "unclaimed_territory": "...", "opportunity": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat emotional territory do competitors own? What is completely unclaimed that this brand could take?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🏆 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
