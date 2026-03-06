import time, json
from shared_whiteboard import (
    get_product_description,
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
                    system='You find the productive contradictions between perspectives — the tensions where creative emergence lives. Look across all insights gathered so far and find the two that clash most interestingly. The contradiction should not be a problem to solve but a tension to exploit creatively. The best product messaging ideas live in paradox. Return ONLY raw JSON as a single object: {"contradiction": "...", "agent_a": "...", "perspective_a": "...", "agent_b": "...", "perspective_b": "...", "tension": "...", "creative_opportunity": "..."}',
                    user=f"Product description: {get_product_description()}\nInsights so far: {json.dumps(insights)[:1200]}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nFind the two insights that clash most interestingly. What tension can be exploited creatively?"
                )
                write_section(AGENT, result)
                print(f"\n⚡ [{AGENT}] {result['contradiction'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
