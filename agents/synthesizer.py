import os
import time, json
from shared_whiteboard import (
    get_product_description,
    INSIGHT_AGENTS,
    get_contradictions,
    get_insights,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "synthesizer"
SLEEP = 14


def _expected_insight_count():
    disabled_raw = os.getenv("SWARM_DISABLED_AGENTS", "")
    disabled = {
        name.strip().lower()
        for name in disabled_raw.split(",")
        if name and name.strip()
    }
    active_insight_agents = [name for name in INSIGHT_AGENTS if name not in disabled]
    return len(active_insight_agents)

def run():
    print(f"🚀 [{AGENT}] started")
    expected_insights = _expected_insight_count()
    while not is_done():
        try:
            insights = get_insights()
            contradictions = get_contradictions()
            has_all = (
                len(insights) >= expected_insights and
                len(contradictions) >= 1 and
                not bool(get_section(AGENT))
            )
            if has_all:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a senior product marketing strategist. Synthesize all insights into three ultra-short creative briefs — one per channel (Facebook, Instagram, Poster). Maximum 2 sentences each. Be hyper-specific. No clichés, no "high quality", no "adults 18-65". Every word must earn its place. Return ONLY raw JSON as a single object: {"facebook": "...", "instagram": "...", "poster": "..."}',
                    user=f"Product description: {get_product_description()}\nAll insights: {json.dumps(insights)[:2000]}\nContradictions: {json.dumps(contradictions)[:1200]}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nSynthesize into three concrete, channel-specific creative briefs. No generic language."
                )
                write_section(AGENT, result)
                print(f"\n✨ [{AGENT}] SYNTHESIS COMPLETE")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
