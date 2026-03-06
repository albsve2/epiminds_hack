import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "sociologist"
SLEEP = 9

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                result = call_claude(
                    system='You are a sociologist specializing in identity construction through consumer goods. Buying a product is rarely about the product — it is about who the customer is becoming or signaling to others. Find the specific identity the target audience is constructing through purchasing or using this product, and whether the brand\'s current messaging matches that identity aspiration. Be hyper-specific about the target audience — not demographics, but psychographic identity. Return ONLY raw JSON as a single object: {"insight": "...", "identity_signal": "...", "group_they_want_to_join": "...", "what_purchase_says_about_them": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCompetitors: {', '.join(c.get('competitors', []))}\nCustomer insight: {c.get('customer_insight', 'none')}\n\nWho is this customer trying to become? What specific identity group are they trying to join? Define the target audience with precision — not age range, but who they are."
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
