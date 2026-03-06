import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import threading, time
from blackboard import init_blackboard, get_state, is_done, INITIAL_STATE

# import all agents
from agents.cultural      import run as cultural_run
from agents.behavioral    import run as behavioral_run
from agents.neuroscience  import run as neuroscience_run
from agents.sociologist   import run as sociologist_run
from agents.linguist      import run as linguist_run
from agents.contrarian    import run as contrarian_run
from agents.competitor    import run as competitor_run
from agents.contradiction import run as contradiction_run
from agents.synthesizer   import run as synthesizer_run

def monitor():
    while not is_done():
        time.sleep(5)
        state = get_state()
        print(f"\n{'='*50}")
        print(f"  Brand         : {state['campaign']['brand']}")
        print(f"  Insights      : {len(state['insights'])}/7")
        print(f"  Contradictions: {len(state['contradictions'])}")
        print(f"  Synthesis     : {'YES ✨' if state['synthesis'] else 'thinking...'}")
        print(f"{'='*50}")

def print_final_result():
    state = get_state()
    s = state["synthesis"]
    c = state["campaign"]

    print("\n")
    print("█" * 60)
    print(f"  ✨  SWARMINSIGHT — {c['brand'].upper()}")
    print("█" * 60)

    print(f"\n  CAMPAIGN INSIGHT")
    print(f"  {'─'*54}")
    print(f"  {s['campaign_insight']}")

    print(f"\n  EMERGENT MESSAGE")
    print(f"  {'─'*54}")
    print(f"  {s['emergent_message']}")

    print(f"\n  TAGLINE")
    print(f"  {'─'*54}")
    print(f"  \"{s['tagline']}\"")

    print(f"\n  CONCRETE CAMPAIGN IDEA")
    print(f"  {'─'*54}")
    print(f"  {s['concrete_campaign_idea']}")

    print(f"\n  WHY NOBODY ELSE SEES THIS")
    print(f"  {'─'*54}")
    print(f"  {s['why_nobody_else_sees_this']}")

    print(f"\n{'█'*60}\n")

# ── Launch ─────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 SwarmInsight starting...")
    init_blackboard()
    print(f"🎯 Brand  : {INITIAL_STATE['campaign']['brand']}")
    print(f"❓ Problem: {INITIAL_STATE['campaign']['problem']}\n")

    agents = [
        cultural_run, behavioral_run, neuroscience_run,
        sociologist_run, linguist_run, contrarian_run,
        competitor_run, contradiction_run, synthesizer_run,
        monitor
    ]

    threads = []
    for fn in agents:
        t = threading.Thread(target=fn, daemon=True)
        t.start()
        threads.append(t)

    # wait until synthesizer writes synthesis
    while not is_done():
        time.sleep(1)

    print_final_result()
