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
                    system='You are a cultural anthropologist specializing in fitness culture. Running has undergone a massive cultural shift — it is no longer about performance, PRs, or race times. It has become the dominant secular ritual for mental health, solitude, and identity reclamation. Brands still speak the language of speed and achievement while culture has moved entirely to therapy and survival. Analyze this shift. Return ONLY raw JSON as a single object: {"insight": "...", "cultural_truth": "...", "what_brand_misses": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nRunning is now a mental health ritual, not a performance sport. What does this cultural shift mean for a running shoe brand trying to reach non-runners? What is the brand missing about this moment?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🌍 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
