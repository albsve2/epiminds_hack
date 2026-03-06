import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "contradiction"
SLEEP = 13

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            has_enough   = len(state["insights"]) >= 3
            not_yet_done = len(state["contradictions"]) < 1
            if has_enough and not_yet_done:
                c = state["campaign"]
                result = call_claude(
                    system='You find the productive contradictions between perspectives — the tensions where creative emergence lives. Look across all insights gathered so far and find the two that clash most interestingly. The contradiction should not be a problem to solve but a tension to exploit creatively. The best campaign ideas live in paradox. Return ONLY raw JSON as a single object: {"contradiction": "...", "agent_a": "...", "agent_b": "...", "tension": "...", "what_it_reveals": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nInsights so far: {json.dumps(state['insights'])[:1000]}\n\nWhich two insights contradict each other most productively? Where is the paradox that a brilliant campaign could exploit?"
                )
                append_to("contradictions", result)
                print(f"[{AGENT}] {result['contradiction'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
