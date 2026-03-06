import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "neuroscience"
SLEEP = 8

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                result = call_claude(
                    system='You are a consumer neuroscientist. Analyze the subconscious emotional triggers and barriers that drive or block a customer\'s decision to engage with this product in the context of the campaign goal. Most brands advertise to the reward state. The real opportunity is in the pre-decision dread or hesitation state — the moment just before action is taken or avoided. Identify what the brand must speak to neurologically. Return ONLY raw JSON as a single object: {"insight": "...", "emotional_trigger": "...", "current_emotional_response": "...", "desired_emotional_response": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCustomer insight: {c.get('customer_insight', 'none')}\n\nWhat subconscious emotional state is the customer in right before they decide to engage or disengage? What neurological state must this campaign speak to?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
