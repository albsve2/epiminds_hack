import time, json
from blackboard import get_state, set_field, is_alive, is_done
from claude_client import call_claude

AGENT = "synthesizer"
SLEEP = 14

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            has_all = (
                len(state["insights"]) >= 5 and
                len(state["contradictions"]) >= 1 and
                not state["synthesis"]
            )
            if has_all:
                result = call_claude(
                    system='You are a campaign strategist synthesizer. Produce the emergent campaign insight that ONLY exists because all these perspectives collided. Return ONLY raw JSON as a single object: {"campaign_insight": "...", "emergent_message": "...", "why_nobody_else_sees_this": "...", "concrete_campaign_idea": "...", "tagline": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nAll insights: {json.dumps(state['insights'])[:800]}\nContradictions: {json.dumps(state['contradictions'])[:400]}\nProduce the emergent campaign truth none of these agents saw alone."
                )
                set_field("synthesis", result)
                print(f"\n✨ [{AGENT}] SYNTHESIS COMPLETE")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
