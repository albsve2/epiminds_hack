import time
from shared_whiteboard import (
    get_product_description,
    get_section,
    read_whiteboard,
    write_section,
    is_done,
)
from claude_client import call_claude

AGENT = "video_script"
SLEEP = 11


def run():
    print(f"🚀 [{AGENT}] started")
    while not is_done():
        try:
            already_contributed = bool(get_section(AGENT))
            if not already_contributed:
                whiteboard_context = read_whiteboard()
                script = call_claude(
                    system=(
                        "You are a direct-response video ad copywriter. "
                        "Write exactly one 60-second ad script for this product. "
                        "Return ONLY the final script text in plain text. "
                        "Do not return JSON. Do not add headings, notes, bullets, timestamps, "
                        "or explanation."
                    ),
                    user=(
                        f"Product description: {get_product_description()}\n"
                        f"Shared whiteboard context:\n{whiteboard_context[:5000]}\n"
                        "Create one compelling 60-second vertical video ad script with a strong hook, "
                        "problem, solution, social proof, and CTA. Output only the script text."
                    ),
                    parse_json=False,
                )
                write_section(AGENT, script)
                print(f"\n🎬 [{AGENT}] script generated")
        except Exception as e:
            print(f"[{AGENT} error] {e}")
        time.sleep(SLEEP)


if __name__ == "__main__":
    run()
