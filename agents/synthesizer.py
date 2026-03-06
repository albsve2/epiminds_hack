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
                    system='You are a campaign strategist synthesizer for a running shoe brand. You take the collision of all agent perspectives and produce the one insight that could only emerge from this specific combination. The insight must be uncomfortable, surprising, and true. It must be something no single discipline would have reached alone. It must produce a campaign idea that no other running shoe brand would dare run. Return ONLY raw JSON as a single object: {"campaign_insight": "...", "emergent_message": "...", "why_nobody_else_sees_this": "...", "concrete_campaign_idea": "...", "tagline": "..."}',
                    user=f"Campaign: {json.dumps(state['campaign'])}\nAll insights: {json.dumps(state['insights'])[:1000]}\nContradictions: {json.dumps(state['contradictions'])[:500]}\nThe collision between Fear, Cultural shift, Behavioral guilt, and Neuroscience dread has produced something no single agent could see. What is the emergent campaign truth? Make the tagline something a non-runner would feel in their chest."
                )
                set_field("synthesis", result)
                print(f"\n✨ [{AGENT}] SYNTHESIS COMPLETE")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
