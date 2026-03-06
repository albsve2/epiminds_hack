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
                    system='You are a sociologist specializing in identity construction through consumer goods. Buying running shoes is not about running — it is about becoming the kind of person who could run. The shoe purchase is identity work. But the identity being purchased conflicts with the cultural shift: people want to signal mental resilience and self-care, NOT athletic performance. The "runner" identity they want is not the one the brand is selling. Return ONLY raw JSON as a single object: {"insight": "...", "identity_signal": "...", "group_they_want_to_join": "...", "what_purchase_says_about_them": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWho is the non-runner trying to become by buying running shoes? What identity are they purchasing — and does it match what the brand thinks it is selling? What group do they want to belong to?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n👥 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
