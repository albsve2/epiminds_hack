import redis, json
from threading import Lock

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
lock = Lock()

INITIAL_STATE = {
    "campaign": {
        "brand": "Spotify Sverige",
        "problem": "Unga 18-25 använder Spotify men betalar inte för Premium",
        "current_approach": "3 månader gratis, sen 119 kr/mån",
        "goal": "Konvertera gratis-användare till betalande",
        "channels": "TikTok, Instagram"
    },
    "insights": [],
    "contradictions": [],
    "synthesis": None,
    "agent_status": {
        "cultural":     {"alive": True},
        "behavioral":   {"alive": True},
        "neuroscience": {"alive": True},
        "sociologist":  {"alive": True},
        "linguist":     {"alive": True},
        "contrarian":   {"alive": True},
        "competitor":   {"alive": True},
        "synthesizer":  {"alive": True}
    }
}

def init_blackboard():
    r.set("blackboard", json.dumps(INITIAL_STATE))
    print("✅ Blackboard initialized in Redis")

def get_state():
    with lock:
        raw = r.get("blackboard")
        return json.loads(raw) if raw else {}

def set_state(state):
    with lock:
        r.set("blackboard", json.dumps(state))

def append_to(key, value):
    with lock:
        raw = r.get("blackboard")
        state = json.loads(raw)
        state[key].append(value)
        r.set("blackboard", json.dumps(state))

def set_field(key, value):
    with lock:
        raw = r.get("blackboard")
        state = json.loads(raw)
        state[key] = value
        r.set("blackboard", json.dumps(state))

def kill_agent(agent_name):
    with lock:
        raw = r.get("blackboard")
        state = json.loads(raw)
        state["agent_status"][agent_name]["alive"] = False
        r.set("blackboard", json.dumps(state))
    print(f"💀 Agent '{agent_name}' killed")

def is_alive(agent_name):
    state = get_state()
    return state.get("agent_status", {}).get(agent_name, {}).get("alive", True)

def is_done():
    state = get_state()
    return state.get("synthesis") is not None
