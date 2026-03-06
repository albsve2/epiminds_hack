import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "behavioral"
SLEEP = 7

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                result = call_claude(
                    system='You are a behavioral economist. Analyze the real purchase and usage behavior of the target audience for this product and campaign goal. People almost never behave the way they claim they will. Find the gap between stated motivation and actual behavior. What is the real psychological driver of the purchase? What does the customer tell themselves vs what they actually do? Return ONLY raw JSON as a single object: {"insight": "...", "stated_behavior": "...", "real_behavior": "...", "why_the_gap": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCustomer insight: {c.get('customer_insight', 'none')}\n\nWhat is the real behavioral gap in this category? What does the customer tell themselves vs what they actually do?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
