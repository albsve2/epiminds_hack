import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "contradiction"
SLEEP = 13

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            has_enough   = len(state["insights"]) >= 3
            not_yet_done = len(state["contradictions"]) < 1
            if has_enough and not_yet_done:
                result = call_claude(
                    system='You find contradictions between marketing perspectives. Where do two agents fundamentally disagree about the customer or the strategy? Return ONLY raw JSON as a single object: {"contradiction": "...", "agent_a": "...", "agent_b": "...", "tension": "...", "what_it_reveals": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nInsights so far: {json.dumps(state['insights'])[:600]}\nFind the most important contradiction between these perspectives."
                )
                append_to("contradictions", result)
                print(f"\n⚡ [{AGENT}] {result['contradiction'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
