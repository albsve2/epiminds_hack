import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "cultural"
SLEEP = 6

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                prev = c.get("previous_campaigns", "")
                prev_context = f"\nPrevious campaigns for context:\n{prev[:600]}" if prev else ""
                result = call_claude(
                    system='You are a cultural anthropologist. Analyze the cultural moment this product and campaign goal exist within. What cultural shifts are happening in this category that most brands are missing? What does this product mean to people beyond its functional use? What is the gap between how the brand talks and how culture actually moves? Return ONLY raw JSON as a single object: {"insight": "...", "cultural_truth": "...", "what_brand_misses": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCompetitors: {', '.join(c.get('competitors', []))}\nCustomer insight: {c.get('customer_insight', 'none')}{prev_context}\n\nWhat is the cultural truth this brand needs to understand right now?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
