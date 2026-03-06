import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "neuroscience"
SLEEP = 8

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a consumer neuroscientist. Analyze the subconscious emotional triggers and barriers that drive or block a customer\'s decision to engage with this product in the context of the product. Most brands advertise to the reward state. The real opportunity is in the pre-decision dread or hesitation state — the moment just before action is taken or avoided. Identify what the brand must speak to neurologically. Return ONLY raw JSON as a single object: {"insight": "...", "pre_decision_state": "...", "subconscious_trigger": "...", "subconscious_barrier": "...", "what_brand_must_say": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is the subconscious emotional state just before the customer acts or avoids? What neurological trigger must the brand speak to?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🧬 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
