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
                    system='You are a behavioral economist specializing in fitness and consumer guilt. People do not buy running shoes because they are motivated — they buy them because they feel guilty about not exercising. The purchase IS the exercise, psychologically. They buy the shoes to become the person who runs, not to run. This creates a fundamental gap between stated motivation and actual behavior. Return ONLY raw JSON as a single object: {"insight": "...", "stated_behavior": "...", "real_behavior": "...", "why_the_gap": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nPeople buy running shoes out of guilt and aspiration, not motivation. Where is the real gap between what they tell themselves and what actually happens? Why does the purchase feel like enough?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🧠 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
