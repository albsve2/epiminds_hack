import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import threading, time
from datetime import datetime
from blackboard import init_blackboard, get_state, is_done

from agents.cultural      import run as cultural_run
from agents.behavioral    import run as behavioral_run
from agents.neuroscience  import run as neuroscience_run
from agents.sociologist   import run as sociologist_run
from agents.linguist      import run as linguist_run
from agents.contrarian    import run as contrarian_run
from agents.fear          import run as fear_run
from agents.contradiction import run as contradiction_run
from agents.synthesizer   import run as synthesizer_run

BRAND_VOICE_FILE = os.path.join(os.path.dirname(__file__), "brand_voice.md")
CAMPAIGN_HISTORY_FILE = os.path.join(os.path.dirname(__file__), "campaign_history.md")


def load_brand_voice() -> str:
    if os.path.exists(BRAND_VOICE_FILE):
        with open(BRAND_VOICE_FILE, "r") as f:
            content = f.read().strip()
        return content
    return ""


def save_brand_voice(voice: str):
    with open(BRAND_VOICE_FILE, "w") as f:
        f.write(voice)


def load_campaign_history() -> str:
    if os.path.exists(CAMPAIGN_HISTORY_FILE):
        with open(CAMPAIGN_HISTORY_FILE, "r") as f:
            return f.read().strip()
    return ""


def append_campaign_to_history(campaign: dict, synthesis: dict):
    fb = synthesis.get("facebook", {})
    ig = synthesis.get("instagram", {})
    poster = synthesis.get("poster", {})
    entry_lines = [
        f"## {campaign.get('product', 'Unknown')} — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Goal:** {campaign.get('goal', '')} | **Market:** {campaign.get('market', '')}",
        f"**Core Insight:** {synthesis.get('core_insight', '')}",
        f"**Facebook:** {fb.get('headline', '')} / {fb.get('body', '')}",
        f"**Instagram:** {ig.get('caption', '')}",
        f"**Poster:** {poster.get('headline', '')} — {poster.get('tagline', '')}",
        "",
        "---",
        "",
    ]
    with open(CAMPAIGN_HISTORY_FILE, "a") as f:
        f.write("\n".join(entry_lines) + "\n")


def collect_inputs() -> dict:
    product = "HOKA Clifton 9"
    competitors = ""
    goal = ""
    budget = ""
    channels = ""
    market = ""
    timeline = ""
    customer_insight = ""

    brand_voice = load_brand_voice()
    if brand_voice:
        save_brand_voice(brand_voice)

    return {
        "product": product,
        "competitors": competitors,
        "goal": goal,
        "budget": budget,
        "channels": channels,
        "market": market,
        "timeline": timeline,
        "customer_insight": customer_insight,
        "brand_voice": brand_voice,
    }


def monitor():
    while not is_done():
        time.sleep(5)
        state = get_state()
        print(f"\n{'='*50}")
        print(f"  Product       : {state['campaign'].get('product', '')}")
        print(f"  Insights      : {len(state['insights'])}/7")
        print(f"  Contradictions: {len(state['contradictions'])}")
        print(f"  Synthesis     : {'YES' if state['synthesis'] else 'thinking...'}")
        print(f"{'='*50}")


def print_final_result(campaign: dict):
    state = get_state()
    s = state["synthesis"]
    c = campaign

    W = 60

    def box(title, lines):
        print(f"\n  ┌{'─'*(W-4)}┐")
        print(f"  │ {title:<{W-6}} │")
        print(f"  ├{'─'*(W-4)}┤")
        for line in lines:
            # wrap long lines
            while len(line) > W - 6:
                print(f"  │ {line[:W-6]} │")
                line = line[W-6:]
            print(f"  │ {line:<{W-6}} │")
        print(f"  └{'─'*(W-4)}┘")

    print("\n")
    print("=" * W)
    print(f"  SWARMINSIGHT — {c['product'].upper()[:W-18]}")
    print("=" * W)
    print(f"\n  CORE INSIGHT")
    print(f"  {s.get('core_insight', '')}")

    fb = s.get("facebook", {})
    box("FACEBOOK", [
        f"Headline : {fb.get('headline', '')}",
        f"Body     : {fb.get('body', '')}",
        f"CTA      : {fb.get('cta', '')}",
    ])

    ig = s.get("instagram", {})
    box("INSTAGRAM", [
        f"Caption  : {ig.get('caption', '')}",
        f"Visual   : {ig.get('visual_direction', '')}",
        f"Tags     : {ig.get('hashtags', '')}",
    ])

    poster = s.get("poster", {})
    box("POSTER", [
        f"Headline : {poster.get('headline', '')}",
        f"Subline  : {poster.get('subline', '')}",
        f"Tagline  : {poster.get('tagline', '')}",
    ])

    print(f"\n{'='*W}\n")

    append_campaign_to_history(c, s)
    print("  Saved to campaign_history.md\n")


if __name__ == "__main__":
    campaign = collect_inputs()

    history = load_campaign_history()
    if history:
        campaign["previous_campaigns"] = history
    else:
        campaign["previous_campaigns"] = ""

    print("\nSwarmInsight starting...")
    init_blackboard(campaign)
    print(f"  Product : {campaign['product']}")
    print(f"  Goal    : {campaign['goal']}")
    channels = campaign['channels']
    print(f"  Channels: {', '.join(channels) if isinstance(channels, list) else channels}\n")

    agents = [
        cultural_run, behavioral_run, neuroscience_run,
        sociologist_run, linguist_run, contrarian_run,
        fear_run, contradiction_run, synthesizer_run,
        monitor
    ]

    threads = []
    for fn in agents:
        t = threading.Thread(target=fn, daemon=True)
        t.start()
        threads.append(t)

    while not is_done():
        time.sleep(1)

    print_final_result(campaign)
