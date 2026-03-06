import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "fear"
SLEEP = 12

def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                result = call_claude(
                    system='You are a psychologist specializing in consumer barriers and channel behavior. Every product category has specific fears, embarrassments, and friction points that brands refuse to name honestly — they all project confidence instead. Find the real specific barriers for this audience. Also consider how the campaign channels affect how the message should land: what tone and angle works on each channel, and what would feel invasive or wrong. Return ONLY raw JSON as a single object: {"insight": "...", "real_barriers": "...", "what_brands_refuse_to_name": "...", "channel_considerations": "..."}',
                    user=f"Product description: {get_product_description()}\nShared whiteboard context:\n{whiteboard_context[:5000]}\nWhat are the real fears, embarrassments, and friction points this audience has? What are brands refusing to name honestly? How should the message differ by channel?"
                )
                result["agent"] = AGENT
                write_section(AGENT, result)
                print(f"\n😨 [{AGENT}] {result['insight'][:80]}...")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
