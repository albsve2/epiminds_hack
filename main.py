import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import threading, time
from shared_whiteboard import (
    get_contradictions,
    get_insights,
    get_product_description,
    get_sections,
    get_synthesis,
    finish_whiteboard_run_copy,
    is_done,
    reset_agent_sections,
    set_product_description,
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
        product_description = get_product_description()
        print(f"\n{'='*50}")
        print(f"  Product       : {product_description[:80]}")
        print(f"  Insights      : {len(insights)}/9")
        print(f"  Contradictions: {len(contradictions)}")
        print(f"  Synthesis     : {'YES ✨' if synthesis else 'thinking...'}")
        print(f"{'='*50}")

def print_final_result(synthesis):
    s = synthesis or {}
    product_description = get_product_description()

    print("\n")
    print("█" * 60)
    print("  ✨  SWARMINSIGHT")
    print("█" * 60)
    print(f"  Product: {product_description}")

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


def _product_description_snapshot():
    return get_product_description()


def run_swarm(product_description=None, timeout_seconds=240):
    # The whiteboard and product description are global shared state, so runs are serialized.
    with _RUN_LOCK:
        run_copy_path = None
        original_product_description = _product_description_snapshot()
        try:
            if product_description:
                set_product_description(product_description)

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
                "product_description": _product_description_snapshot(),
                "insights": get_insights(),
                "contradictions": get_contradictions(),
                "synthesis": get_synthesis(),
                "sections": get_sections(),
            }
        finally:
            set_product_description(original_product_description)
            finish_whiteboard_run_copy(run_copy_path)

if __name__ == "__main__":
    print("🚀 SwarmInsight starting...")
    print(f"🧾 Product: {get_product_description()}\n")

    # Start a monitor in CLI mode for live progress logs.
    threading.Thread(target=monitor, daemon=True).start()
    result = run_swarm(timeout_seconds=240)

    print_final_result(result.get("synthesis"))
