import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import json
import threading, time
from shared_whiteboard import (
    INSIGHT_AGENTS,
    get_contradictions,
    get_insights,
    get_product_description,
    get_section,
    get_sections,
    get_synthesis,
    finish_whiteboard_run_copy,
    is_done,
    reset_agent_sections,
    section_has_content,
    set_product_description,
    start_whiteboard_run_copy,
)

# import all agents
from agents.cultural import run as cultural_run
from agents.behavioral import run as behavioral_run
from agents.neuroscience import run as neuroscience_run
from agents.sociologist import run as sociologist_run
from agents.linguist import run as linguist_run
from agents.competitor import run as contrarian_run
from agents.contrarian import run as fear_run
from agents.meta import run as meta_run
from agents.youtube_tiktok import run as youtube_tiktok_run
from agents.video_script import run as video_script_run
from agents.contradiction import run as contradiction_run
from agents.synthesizer import run as synthesizer_run


_RUN_LOCK = threading.Lock()
_STATUS_LOCK = threading.RLock()
_STATUS_FILE = os.path.join(os.path.dirname(__file__), "core", "run_status.json")


def _parse_disabled_agents():
    # Keep linguist disabled by default for resilience demos; override with SWARM_DISABLED_AGENTS.
    raw = os.getenv("SWARM_DISABLED_AGENTS", "linguist")
    return {
        name.strip().lower()
        for name in raw.split(",")
        if name and name.strip()
    }


DISABLED_AGENTS = _parse_disabled_agents()

AGENT_ORDER = [
    "cultural",
    "behavioral",
    "neuroscience",
    "sociologist",
    "linguist",
    "contrarian",
    "fear",
    "meta",
    "youtube_tiktok",
    "video_script",
    "contradiction",
    "synthesizer",
]


def _blank_agent_statuses():
    return {
        name: {
            "status": "idle",
            "started_at": None,
            "completed_at": None,
            "error": "",
            "section_text": "",
        }
        for name in AGENT_ORDER
    }


_RUN_STATUS = {
    "is_running": False,
    "started_at": None,
    "finished_at": None,
    "agent_statuses": _blank_agent_statuses(),
}


def _persist_run_status_locked():
    os.makedirs(os.path.dirname(_STATUS_FILE), exist_ok=True)
    temp_path = f"{_STATUS_FILE}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(_RUN_STATUS, f, ensure_ascii=True, indent=2)
    os.replace(temp_path, _STATUS_FILE)


def _load_persisted_run_status():
    try:
        with open(_STATUS_FILE, "r", encoding="utf-8") as f:
            parsed = json.load(f)
            if isinstance(parsed, dict):
                return parsed
    except Exception:
        return None
    return None


def _set_run_started(now):
    with _STATUS_LOCK:
        _RUN_STATUS["is_running"] = True
        _RUN_STATUS["started_at"] = now
        _RUN_STATUS["finished_at"] = None
        _RUN_STATUS["agent_statuses"] = {
            name: {
                "status": "pending",
                "started_at": None,
                "completed_at": None,
                "error": "",
                "section_text": "",
            }
            for name in AGENT_ORDER
        }
        _persist_run_status_locked()


def _set_run_finished(now):
    with _STATUS_LOCK:
        _RUN_STATUS["is_running"] = False
        _RUN_STATUS["finished_at"] = now
        _persist_run_status_locked()


def _set_agent_started(agent_name, now):
    with _STATUS_LOCK:
        agent = _RUN_STATUS["agent_statuses"][agent_name]
        agent["status"] = "running"
        agent["started_at"] = now
        agent["error"] = ""
        _persist_run_status_locked()


def _set_agent_completed(agent_name, now):
    with _STATUS_LOCK:
        agent = _RUN_STATUS["agent_statuses"][agent_name]
        agent["status"] = "completed"
        agent["completed_at"] = now
        agent["section_text"] = get_section(agent_name)
        _persist_run_status_locked()


def _set_agent_error(agent_name, now, error):
    with _STATUS_LOCK:
        agent = _RUN_STATUS["agent_statuses"][agent_name]
        agent["status"] = "error"
        agent["completed_at"] = now
        agent["error"] = str(error)
        _persist_run_status_locked()


def get_run_status_snapshot():
    persisted = _load_persisted_run_status()
    if persisted:
        return persisted

    with _STATUS_LOCK:
        return {
            "is_running": _RUN_STATUS["is_running"],
            "started_at": _RUN_STATUS["started_at"],
            "finished_at": _RUN_STATUS["finished_at"],
            "agent_statuses": {
                name: dict(status)
                for name, status in _RUN_STATUS["agent_statuses"].items()
            },
        }

def monitor():
    expected_insights = len(INSIGHT_AGENTS)
    while not is_done():
        time.sleep(5)
        insights = get_insights()
        contradictions = get_contradictions()
        synthesis = get_synthesis()
        product_description = get_product_description()
        print(f"\n{'='*50}")
        print(f"  Product       : {product_description[:80]}")
        print(f"  Insights      : {len(insights)}/{expected_insights}")
        print(f"  Contradictions: {len(contradictions)}")
        print(f"  Synthesis     : {'YES ✨' if synthesis else 'thinking...'}")
        print(f"{'='*50}")

def print_final_result(synthesis):
    s = synthesis or {}
    product_description = get_product_description()

    print("\n")
    print("█" * 60)
    print("  ✨  SWARMINSIGHT")
    print("█" * 60)
    print(f"  Product: {product_description}")

    print(f"\n  CREATIVE BRIEFS")
    print(f"  {'─'*54}")
    if not isinstance(s, dict):
        print(f"  {s}")
    else:
        for key in ["facebook", "instagram", "poster"]:
            print(f"\n  {key.upper()}")
            print(f"  {'·'*54}")
            print(f"  {s.get(key, 'N/A')}")

    print(f"\n{'█'*60}\n")


def _product_description_snapshot():
    return get_product_description()


def run_swarm(product_description=None, timeout_seconds=240):
    # The whiteboard and product description are global shared state, so runs are serialized.
    with _RUN_LOCK:
        run_copy_path = None
        original_product_description = _product_description_snapshot()
        try:
            if product_description:
                set_product_description(product_description)

            run_copy_path = start_whiteboard_run_copy()
            reset_agent_sections()
            _set_run_started(time.time())

            agents = [
                ("cultural", cultural_run),
                ("behavioral", behavioral_run),
                ("neuroscience", neuroscience_run),
                ("sociologist", sociologist_run),
                ("linguist", linguist_run),
                ("contrarian", contrarian_run),
                ("fear", fear_run),
                ("meta", meta_run),
                ("youtube_tiktok", youtube_tiktok_run),
                ("video_script", video_script_run),
                ("contradiction", contradiction_run),
                ("synthesizer", synthesizer_run),
            ]

            if "synthesizer" in DISABLED_AGENTS:
                raise ValueError("synthesizer cannot be disabled because runs complete when it writes output")

            threads = []

            def run_agent(agent_name, fn):
                _set_agent_started(agent_name, time.time())
                try:
                    fn()
                    if section_has_content(agent_name):
                        _set_agent_completed(agent_name, time.time())
                except Exception as exc:
                    _set_agent_error(agent_name, time.time(), exc)
                    raise

            for agent_name, fn in agents:
                if agent_name in DISABLED_AGENTS:
                    _set_agent_error(
                        agent_name,
                        time.time(),
                        f"Agent '{agent_name}' is intentionally disabled via SWARM_DISABLED_AGENTS",
                    )
                    continue
                t = threading.Thread(target=run_agent, args=(agent_name, fn), daemon=True)
                t.start()
                threads.append(t)

            started_at = time.time()
            while not is_done():
                if timeout_seconds and (time.time() - started_at) > timeout_seconds:
                    raise TimeoutError(f"Swarm run exceeded timeout of {timeout_seconds} seconds")
                time.sleep(1)

            # Ensure all agent threads finish before the temporary whiteboard is cleaned up.
            for t in threads:
                t.join()

            return {
                "product_description": _product_description_snapshot(),
                "insights": get_insights(),
                "contradictions": get_contradictions(),
                "synthesis": get_synthesis(),
                "sections": get_sections(),
            }
        finally:
            _set_run_finished(time.time())
            set_product_description(original_product_description)
            finish_whiteboard_run_copy(run_copy_path)

if __name__ == "__main__":
    print("🚀 SwarmInsight starting...")
    print(f"🧾 Product: {get_product_description()}\n")

    # Start a monitor in CLI mode for live progress logs.
    threading.Thread(target=monitor, daemon=True).start()
    result = run_swarm(timeout_seconds=240)

    print_final_result(result.get("synthesis"))
