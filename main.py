import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import threading, time
from shared_whiteboard import (
    CAMPAIGN,
    get_contradictions,
    get_insights,
    get_synthesis,
    is_done,
    reset_agent_sections,
)

# import all agents
from cultural import run as cultural_run
from behavioral import run as behavioral_run
from contrarian import run as contrarian_run
from competitor import run as competitor_run
from contradiction import run as contradiction_run
from synthesizer import run as synthesizer_run

def monitor():
    while not is_done():
        time.sleep(5)
        insights = get_insights()
        contradictions = get_contradictions()
        synthesis = get_synthesis()
        print(f"\n{'='*50}")
        print(f"  Brand         : {CAMPAIGN['brand']}")
        print(f"  Insights      : {len(insights)}/4")
        print(f"  Contradictions: {len(contradictions)}")
        print(f"  Synthesis     : {'YES ✨' if synthesis else 'thinking...'}")
        print(f"{'='*50}")

def print_final_result():
    s = get_synthesis() or {}
    c = CAMPAIGN

    print("\n")
    print("█" * 60)
    print(f"  ✨  SWARMINSIGHT — {c['brand'].upper()}")
    print("█" * 60)

    print(f"\n  TARGET INTERESTS")
    print(f"  {'─'*54}")
    if not isinstance(s, dict):
        print(f"  {s}")
    else:
        for key in ["Meta Interests", "Google Ads Audiences", "TikTok Interests / Communities"]:
            print(f"\n  {key}")
            print(f"  {'·'*54}")
            print(f"  {s.get(key, 'N/A')}")

    print(f"\n{'█'*60}\n")

if __name__ == "__main__":
    print("🚀 SwarmInsight starting...")
    reset_agent_sections()
    print(f"🎯 Brand  : {CAMPAIGN['brand']}")
    print(f"❓ Problem: {CAMPAIGN['problem']}\n")

    agents = [
        cultural_run,
        behavioral_run,
        contrarian_run,
        competitor_run,
        contradiction_run,
        synthesizer_run,
        monitor,
    ]

    threads = []
    for fn in agents:
        t = threading.Thread(target=fn, daemon=True)
        t.start()
        threads.append(t)

    while not is_done():
        time.sleep(1)

    print_final_result()
