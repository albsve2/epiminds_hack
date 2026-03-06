import time, json
from blackboard import get_state, append_to, is_alive, is_done
from claude_client import call_claude

AGENT = "linguist"
SLEEP = 10

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            already_contributed = any(i["agent"] == AGENT for i in state["insights"])
            if not already_contributed:
                c = state["campaign"]
                brand_voice = c.get("brand_voice", "")
                voice_context = f"\nCurrent brand voice: {brand_voice}" if brand_voice else ""
                result = call_claude(
                    system='You are a linguist and language strategist. Every category has an industry vocabulary that brands use — and a completely different vocabulary that customers actually use. Find the vocabulary gap for this product. Also identify specific phrases the brand must never say (what NOT to say) because they signal inauthenticity, sound like every other brand, or alienate the target customer. Give concrete example phrases from both sides. Return ONLY raw JSON as a single object: {"insight": "...", "brand_vocabulary": "...", "customer_vocabulary": "...", "what_not_to_say": "...", "the_gap": "..."}',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nChannels: {', '.join(c.get('channels', []))}{voice_context}\n\nWhat words does this industry use? What words does the actual customer use? What should this brand never say, and why?"
                )
                result["agent"] = AGENT
                append_to("insights", result)
                print(f"[{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
