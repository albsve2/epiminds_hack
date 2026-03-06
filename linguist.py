import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "linguist"
SLEEP = 10

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a linguist and language strategist. Find the gap between the words the brand uses and the words customers actually use. Return ONLY raw JSON as a single object: {"insight": "...", "brand_vocabulary": "...", "customer_vocabulary": "...", "the_gap": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat words does the brand use vs what words do customers actually use about this product?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🔤 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
