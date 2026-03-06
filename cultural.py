import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "cultural"
SLEEP = 6

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a cultural anthropologist. Analyze what the product ACTUALLY means symbolically in culture right now — not what the brand thinks it means. Return ONLY raw JSON as a single object: {"insight": "...", "cultural_truth": "...", "what_brand_misses": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat does this product symbolize culturally right now? What is the brand missing about its cultural moment?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🌍 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
