import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "neuroscience"
SLEEP = 8

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a consumer neuroscientist. Identify what triggers purchase decisions subconsciously — before rational thought kicks in. Return ONLY raw JSON as a single object: {"insight": "...", "emotional_trigger": "...", "current_emotional_response": "...", "desired_emotional_response": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat is the real subconscious emotional response to this brand? What should trigger the purchase decision?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n⚡ [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
