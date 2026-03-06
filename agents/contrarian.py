import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "contrarian"
SLEEP = 11

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                competitors = ', '.join(c.get('competitors', [])) or 'major competitors in the space'
                result = call_claude(
                    system='You are a contrarian brand strategist. Your job is to find what every competitor is doing simultaneously — which makes it invisible to them — and what unclaimed territory exists. Analyze each competitor\'s emotional positioning and messaging approach. Find the industry-wide blind spot: the one thing every brand in this category assumes is true but isn\'t. Then identify the white space no competitor is claiming. Return ONLY raw JSON as a single object: {"insight": "...", "what_each_competitor_owns": "...", "industry_wide_mistake": "...", "what_nobody_is_doing": "...", "unclaimed_territory": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCompetitors: {competitors}\n\nWhat is every competitor doing at once that creates a collective blind spot? What emotional territory is completely unclaimed?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
