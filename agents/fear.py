import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "fear"
SLEEP = 12

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                channels = ', '.join(c.get('channels', [])) or 'digital channels'
                result = call_claude(
                    system='You are a psychologist specializing in consumer barriers and channel behavior. Every product category has specific fears, embarrassments, and friction points that brands refuse to name honestly — they all project confidence instead. Find the real specific barriers for this audience. Also consider how the campaign channels affect how the message should land: what tone and angle works on each channel, and what would feel invasive or wrong. Return ONLY raw JSON as a single object: {"insight": "...", "the_fears": "...", "why_nobody_talks_about_it": "...", "what_honest_looks_like": "...", "channel_angles": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nChannels: {channels}\nCustomer insight: {c.get('customer_insight', 'none')}\n\nWhat are the real specific fears or barriers that stop this customer? What would honest messaging look like? For each channel ({channels}), what specific angle or tone works best?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
