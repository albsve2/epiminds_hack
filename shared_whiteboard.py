import json
import os
import shutil
import tempfile
import threading

TEMPLATE_WHITEBOARD_PATH = os.path.join(os.path.dirname(__file__), "core", "shared_whiteboard.md")
_WORKING_WHITEBOARD_PATH = TEMPLATE_WHITEBOARD_PATH

PRODUCT_DESCRIPTION = (
    "A music streaming app used by young adults in Sweden where many stay on free tier "
    "instead of paying for premium"
)

SECTION_MARKERS = {
    "cultural": (
        "<!-- START_AGENT_CULTURAL_INSIGHTS -->",
        "<!-- END_AGENT_CULTURAL_INSIGHTS -->",
    ),
    "behavioral": (
        "<!-- START_AGENT_BEHAVIORAL_INSIGHTS -->",
        "<!-- END_AGENT_BEHAVIORAL_INSIGHTS -->",
    ),
    "neuroscience": (
        "<!-- START_AGENT_NEUROSCIENCE_INSIGHTS -->",
        "<!-- END_AGENT_NEUROSCIENCE_INSIGHTS -->",
    ),
    "sociologist": (
        "<!-- START_AGENT_SOCIOLOGIST_INSIGHTS -->",
        "<!-- END_AGENT_SOCIOLOGIST_INSIGHTS -->",
    ),
    "linguist": (
        "<!-- START_AGENT_LINGUIST_INSIGHTS -->",
        "<!-- END_AGENT_LINGUIST_INSIGHTS -->",
    ),
    "contrarian": (
        "<!-- START_AGENT_CONTRARIAN_INSIGHTS -->",
        "<!-- END_AGENT_CONTRARIAN_INSIGHTS -->",
    ),
    "fear": (
        "<!-- START_AGENT_FEAR_INSIGHTS -->",
        "<!-- END_AGENT_FEAR_INSIGHTS -->",
    ),
    "meta": (
        "<!-- START_AGENT_META_INSIGHTS -->",
        "<!-- END_AGENT_META_INSIGHTS -->",
    ),
    "youtube_tiktok": (
        "<!-- START_AGENT_YOUTUBE_TIKTOK_INSIGHTS -->",
        "<!-- END_AGENT_YOUTUBE_TIKTOK_INSIGHTS -->",
    ),
    "video_script": (
        "<!-- START_AGENT_VIDEO_SCRIPT_INSIGHTS -->",
        "<!-- END_AGENT_VIDEO_SCRIPT_INSIGHTS -->",
    ),
    "contradiction": (
        "<!-- START_AGENT_CONTRADICTION_INSIGHTS -->",
        "<!-- END_AGENT_CONTRADICTION_INSIGHTS -->",
    ),
    "synthesizer": (
        "<!-- START_AGENT_SYNTHESIZER_INSIGHTS -->",
        "<!-- END_AGENT_SYNTHESIZER_INSIGHTS -->",
    ),
}

INSIGHT_AGENTS = [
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
]

_LOCK = threading.RLock()


def get_active_whiteboard_path():
    with _LOCK:
        return _WORKING_WHITEBOARD_PATH


def get_product_description():
    with _LOCK:
        return PRODUCT_DESCRIPTION


def set_product_description(value):
    global PRODUCT_DESCRIPTION
    with _LOCK:
        PRODUCT_DESCRIPTION = value


def start_whiteboard_run_copy():
    """Create and activate a per-run whiteboard copy from the template file."""
    with _LOCK:
        core_dir = os.path.dirname(TEMPLATE_WHITEBOARD_PATH)
        fd, temp_path = tempfile.mkstemp(prefix="shared_whiteboard_run_", suffix=".md", dir=core_dir)
        os.close(fd)
        shutil.copyfile(TEMPLATE_WHITEBOARD_PATH, temp_path)

        global _WORKING_WHITEBOARD_PATH
        _WORKING_WHITEBOARD_PATH = temp_path
        return temp_path


def finish_whiteboard_run_copy(run_copy_path):
    """Restore template as active file and remove the run copy if it exists."""
    with _LOCK:
        global _WORKING_WHITEBOARD_PATH
        _WORKING_WHITEBOARD_PATH = TEMPLATE_WHITEBOARD_PATH

    if run_copy_path and os.path.exists(run_copy_path):
        try:
            os.remove(run_copy_path)
        except OSError:
            pass


def read_whiteboard():
    with _LOCK:
        with open(_WORKING_WHITEBOARD_PATH, "r", encoding="utf-8") as f:
            return f.read()


def _locate_section(content, agent_name):
    if agent_name not in SECTION_MARKERS:
        raise ValueError(f"Unknown agent section: {agent_name}")

    start_marker, end_marker = SECTION_MARKERS[agent_name]
    start = content.find(start_marker)
    end = content.find(end_marker)

    if start == -1 or end == -1:
        raise ValueError(f"Missing marker block for: {agent_name}")

    body_start = start + len(start_marker)
    if body_start > end:
        raise ValueError(f"Invalid marker order for: {agent_name}")
    return body_start, end


def get_section(agent_name):
    content = read_whiteboard()
    body_start, end = _locate_section(content, agent_name)
    return content[body_start:end].strip()


def section_has_content(agent_name):
    return bool(get_section(agent_name).strip())


def write_section(agent_name, payload):
    serialized = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=True, indent=2)
    serialized = serialized.strip()

    with _LOCK:
        active_path = _WORKING_WHITEBOARD_PATH
        content = read_whiteboard()
        body_start, end = _locate_section(content, agent_name)

        prefix = content[:body_start]
        suffix = content[end:]

        if not serialized:
            replacement = "\n"
        else:
            replacement = "\n" + serialized + "\n"

        updated = prefix + replacement + suffix
        with open(active_path, "w", encoding="utf-8") as f:
            f.write(updated)


def reset_agent_sections():
    for agent_name in SECTION_MARKERS:
        write_section(agent_name, "")


def parse_json_section(agent_name):
    raw = get_section(agent_name)
    if not raw:
        return None

    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list) and parsed:
            return parsed[0]
        return parsed
    except Exception:
        return {"raw": raw}


def get_sections(names=None):
    selected = names or list(SECTION_MARKERS.keys())
    return {name: get_section(name) for name in selected}


def get_insights():
    insights = []
    for agent_name in INSIGHT_AGENTS:
        item = parse_json_section(agent_name)
        if item:
            if isinstance(item, dict):
                item = dict(item)
                item.setdefault("agent", agent_name)
            insights.append(item)
    return insights


def get_contradictions():
    item = parse_json_section("contradiction")
    return [item] if item else []


def get_synthesis():
    return parse_json_section("synthesizer")


def is_done():
    return section_has_content("synthesizer")
