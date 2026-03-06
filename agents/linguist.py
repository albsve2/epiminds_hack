import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "linguist"
SLEEP = 10

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                result = call_claude(
                    system='You are a linguist and language strategist. Running shoe brands speak in the language of performance: "support", "cushioning", "responsiveness", "carbon plate", "race-day ready". But non-runners describe what they actually want from running in completely different terms: "makes me want to go outside", "feels like I could actually do it", "doesn\'t feel like exercise", "I don\'t dread putting them on". This vocabulary gap is the entire communication failure. Be specific and concrete — give real example phrases from each side. Return ONLY raw JSON as a single object: {"insight": "...", "brand_vocabulary": "...", "customer_vocabulary": "...", "the_gap": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nWhat exact words does the running shoe industry use vs what words do non-runners actually use when they talk about wanting to run? Find the specific vocabulary that would make a non-runner feel seen."
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"\n🔤 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
