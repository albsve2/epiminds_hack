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
                    system='You are a consumer neuroscientist specializing in exercise psychology. The moment before someone goes for a run is neurologically complex — threat response, identity conflict, and reward anticipation all fire simultaneously. Running shoe brands advertise to the reward (finish line, endorphins) but the real barrier is the pre-run dread state. Identify the subconscious triggers that move someone from dread to motion. Return ONLY raw JSON as a single object: {"insight": "...", "emotional_trigger": "...", "current_emotional_response": "...", "desired_emotional_response": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat subconscious triggers happen in the 10 minutes before someone either goes for a run or stays on the couch? What neurological state must the brand speak to — not the finish line, but the starting line dread?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n⚡ [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
