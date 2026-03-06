import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import threading, time
from shared_whiteboard import (
    CAMPAIGN,
    get_contradictions,
    get_insights,
    get_sections,
    get_synthesis,
    finish_whiteboard_run_copy,
    is_done,
    reset_agent_sections,
    start_whiteboard_run_copy,
)

# import all agents
from agents.cultural import run as cultural_run
from agents.behavioral import run as behavioral_run
from agents.neuroscience import run as neuroscience_run
from agents.sociologist import run as sociologist_run
from agents.linguist import run as linguist_run
from agents.competitor import run as contrarian_run
from agents.contrarian import run as fear_run
from agents.meta import run as meta_run
from agents.youtube_tiktok import run as youtube_tiktok_run
from agents.contradiction import run as contradiction_run
from agents.synthesizer import run as synthesizer_run


_RUN_LOCK = threading.Lock()

def monitor():
    while not is_done():
        time.sleep(5)
        insights = get_insights()
        contradictions = get_contradictions()
        synthesis = get_synthesis()
        print(f"\n{'='*50}")
        print(f"  Brand         : {CAMPAIGN['brand']}")
        print(f"  Insights      : {len(insights)}/9")
        print(f"  Contradictions: {len(contradictions)}")
        print(f"  Synthesis     : {'YES ✨' if synthesis else 'thinking...'}")
        print(f"{'='*50}")

def print_final_result(synthesis):
    s = synthesis or {}
    c = CAMPAIGN

    print("\n")
    print("█" * 60)
    print(f"  ✨  SWARMINSIGHT — {c['brand'].upper()}")
    print("█" * 60)

    print(f"\n  CREATIVE BRIEFS")
    print(f"  {'─'*54}")
    if not isinstance(s, dict):
        print(f"  {s}")
    else:
        for key in ["facebook", "instagram", "poster"]:
            print(f"\n  {key.upper()}")
            print(f"  {'·'*54}")
            print(f"  {s.get(key, 'N/A')}")

    print(f"\n{'█'*60}\n")


def _campaign_snapshot():
    return dict(CAMPAIGN)


def run_swarm(campaign=None, timeout_seconds=240):
    # The whiteboard and campaign are global shared state, so runs are serialized.
    with _RUN_LOCK:
        run_copy_path = None
        original_campaign = _campaign_snapshot()
        try:
            if campaign:
                # Replace the full campaign payload so agents only receive requested fields.
                CAMPAIGN.clear()
                CAMPAIGN.update({k: v for k, v in campaign.items() if v is not None})

            run_copy_path = start_whiteboard_run_copy()
            reset_agent_sections()

            agents = [
                cultural_run,
                behavioral_run,
                neuroscience_run,
                sociologist_run,
                linguist_run,
                contrarian_run,
                fear_run,
                meta_run,
                youtube_tiktok_run,
                contradiction_run,
                synthesizer_run,
            ]

            threads = []
            for fn in agents:
                t = threading.Thread(target=fn, daemon=True)
                t.start()
                threads.append(t)

            started_at = time.time()
            while not is_done():
                if timeout_seconds and (time.time() - started_at) > timeout_seconds:
                    raise TimeoutError(f"Swarm run exceeded timeout of {timeout_seconds} seconds")
                time.sleep(1)

            # Ensure all agent threads finish before the temporary whiteboard is cleaned up.
            for t in threads:
                t.join()

            return {
                "campaign": _campaign_snapshot(),
                "insights": get_insights(),
                "contradictions": get_contradictions(),
                "synthesis": get_synthesis(),
                "sections": get_sections(),
            }
        finally:
            CAMPAIGN.clear()
            CAMPAIGN.update(original_campaign)
            finish_whiteboard_run_copy(run_copy_path)

if __name__ == "__main__":
    print("🚀 SwarmInsight starting...")
    print(f"🎯 Brand  : {CAMPAIGN['brand']}")
    print(f"❓ Problem: {CAMPAIGN['problem']}\n")

    # Start a monitor in CLI mode for live progress logs.
    threading.Thread(target=monitor, daemon=True).start()
    result = run_swarm(timeout_seconds=240)

    print_final_result(result.get("synthesis"))
