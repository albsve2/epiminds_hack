import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "contrarian"
SLEEP = 11

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a contrarian brand strategist. Your job is to find what every competitor is doing simultaneously — which makes it invisible to them — and what unclaimed territory exists. Analyze each competitor\'s emotional positioning and messaging approach. Find the industry-wide blind spot: the one thing every brand in this category assumes is true but isn\'t. Then identify the white space no competitor is claiming. Return ONLY raw JSON as a single object: {"insight": "...", "what_every_competitor_does": "...", "industry_blind_spot": "...", "unclaimed_territory": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat is every competitor doing simultaneously that makes them invisible? What is the industry-wide blind spot? What white space is completely unclaimed?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n🏆 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
