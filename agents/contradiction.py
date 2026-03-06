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
                    system='You find the productive contradictions between perspectives — the tensions where emergence lives. For this running shoe campaign, the most generative tensions are: Fear vs Cultural (fear is real but culture says running cures fear — so which comes first?), Cultural vs Behavioral (culture says running is mental health salvation but behavior shows people buy shoes and never run — is the purchase itself the mental health act?), and Fear vs Neuroscience (fear is the barrier but it might also be the fuel). Find the tension with the most creative potential. Return ONLY raw JSON as a single object: {"contradiction": "...", "agent_a": "...", "agent_b": "...", "tension": "...", "what_it_reveals": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nInsights so far: {json.dumps(state['insights'])[:800]}\nFind the contradiction between Fear, Cultural, and Behavioral perspectives. Where do they clash most productively? That tension is where the real campaign lives."
                )
                append_to("contradictions", result)
                print(f"\n⚡ [{AGENT}] {result['contradiction'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
