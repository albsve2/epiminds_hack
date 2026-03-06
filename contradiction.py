import time, json
from shared_whiteboard import (
    CAMPAIGN,
    get_insights,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "contradiction"
SLEEP = 13

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            insights = get_insights()
            has_enough = len(insights) >= 3
            not_yet_done = not bool(get_section(AGENT))
            if has_enough and not_yet_done:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You find contradictions between marketing perspectives. Where do two agents fundamentally disagree about the customer or the strategy? Return ONLY raw JSON as a single object: {"contradiction": "...", "agent_a": "...", "agent_b": "...", "tension": "...", "what_it_reveals": "..."}',
                    user=f"Campaign: {json.dumps(CAMPAIGN)}\nInsights so far: {json.dumps(insights)[:1200]}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nFind the most important contradiction between these perspectives."
                )
                write_section(AGENT, result)
                print(f"\n⚡ [{AGENT}] {result['contradiction'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
