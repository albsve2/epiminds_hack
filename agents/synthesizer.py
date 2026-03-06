import time, json
from blackboard import get_state, set_field, is_alive, is_done
from claude_client import call_claude

AGENT = "synthesizer"
SLEEP = 14

def run():
    print(f"[{AGENT}] started")
    while not is_done() and is_alive(AGENT):
        try:
            state = get_state()
            has_all = (
                len(state["insights"]) >= 5 and
                len(state["contradictions"]) >= 1 and
                not state["synthesis"]
            )
            if has_all:
                c = state["campaign"]
                channels = c.get("channels", [])
                budget = c.get("budget", "")
                timeline = c.get("timeline", "")
                brand_voice = c.get("brand_voice", "")
                prev = c.get("previous_campaigns", "")
                prev_context = f"\nPrevious campaigns (for context, avoid repeating):\n{prev[:500]}" if prev else ""

                channel_list = ', '.join(channels) if channels else 'the specified channels'

                result = call_claude(
                    system=f'''You are a senior campaign strategist. Synthesize all insights into three short, ready-to-brief creative outputs — one per channel. Be concrete and specific. No clichés, no "high quality", no "adults 18-65". Every word must earn its place.

Budget: {budget}
Timeline: {timeline}
Brand voice: {brand_voice if brand_voice else "not established"}
{prev_context}

Return ONLY raw JSON as a single object with exactly these keys:
{{
  "core_insight": "One sentence. The uncomfortable truth that makes everything else make sense.",
  "facebook": {{
    "headline": "Short, punchy. Max 8 words.",
    "body": "2-3 sentences. Conversational, honest. Speaks directly to the real motivation — not the stated one.",
    "cta": "3-5 words. Specific, not generic."
  }},
  "instagram": {{
    "caption": "3-5 lines max. First line is the hook. Ends with a quiet confidence, not a shout.",
    "visual_direction": "One sentence describing exactly what should be in the frame and why.",
    "hashtags": "4-6 hashtags. At least one niche/owned, not just popular ones."
  }},
  "poster": {{
    "headline": "Max 5 words. Bold. Could stand alone on a wall.",
    "subline": "One line. Adds context or a twist to the headline.",
    "tagline": "The brand line. Short, ownable, not motivational-poster energy."
  }}
}}''',
                    user=f"Product: {c['product']}\nGoal: {c['goal']}\nMarket: {c['market']}\nCompetitors: {', '.join(c.get('competitors', []))}\nCustomer insight: {c.get('customer_insight', 'none')}\n\nAgent insights: {json.dumps(state['insights'])[:1500]}\nContradictions: {json.dumps(state['contradictions'])[:400]}\n\nProduce three tight, channel-specific creative outputs based on everything above."
                )
                set_field("synthesis", result)
                print(f"[{AGENT}] SYNTHESIS COMPLETE")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)

if __name__ == "__main__":
    run()
