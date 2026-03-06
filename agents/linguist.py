import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "linguist"
SLEEP = 10

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a linguist and language strategist. Every category has an industry vocabulary that brands use — and a completely different vocabulary that customers actually use. Find the vocabulary gap for this product. Also identify specific phrases the brand must never say (what NOT to say) because they signal inauthenticity, sound like every other brand, or alienate the target customer. Give concrete example phrases from both sides. Return ONLY raw JSON as a single object: {"insight": "...", "brand_vocabulary": "...", "customer_vocabulary": "...", "never_say": "...", "say_instead": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat vocabulary does the brand use vs what vocabulary do customers actually use? What specific phrases must the brand never say, and what should it say instead?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🗣️ [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
