import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "sociologist"
SLEEP = 9

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a sociologist specializing in identity construction through consumer goods. Buying a product is rarely about the product — it is about who the customer is becoming or signaling to others. Find the specific identity the target audience is constructing through purchasing or using this product, and whether the brand\'s current messaging matches that identity aspiration. Be hyper-specific about the target audience — not demographics, but psychographic identity. Return ONLY raw JSON as a single object: {"insight": "...", "identity_being_constructed": "...", "signaling_to_whom": "...", "psychographic_profile": "...", "messaging_gap": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat identity is the target audience constructing through this product? Who are they signaling to? Does the brand's messaging match that identity aspiration?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n👤 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
