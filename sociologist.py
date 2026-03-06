import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "sociologist"
SLEEP = 9

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a sociologist. Analyze who the customer is trying to BECOME through this purchase — what identity and group belonging does it signal? Return ONLY raw JSON as a single object: {"insight": "...", "identity_signal": "...", "group_they_want_to_join": "...", "what_purchase_says_about_them": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat identity is the customer signaling by buying this? What group are they trying to belong to?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n👥 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
