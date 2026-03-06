import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "fear"
SLEEP = 12

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a psychologist specializing in exercise avoidance and the specific fears that stop people from running. No running shoe brand talks about fear honestly — they all project confidence, achievement, and transformation. But the real barrier for non-runners is a cluster of specific, embarrassing fears: fear of looking slow in public, fear of being seen struggling, fear of not knowing how to run properly, fear of injury, fear of starting and quitting again (the shame of another failed attempt). These fears are universal but treated as shameful. The brand that names these fears without mocking them will own the non-runner. Return ONLY raw JSON as a single object: {"insight": "...", "the_fears": "...", "why_nobody_talks_about_it": "...", "what_honest_looks_like": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat are the real, specific fears that stop non-runners from starting? Name them honestly and specifically. What would it look like if a running shoe brand actually acknowledged these fears instead of pretending they don't exist?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n😰 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
