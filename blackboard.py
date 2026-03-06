import redis, json
from threading import Lock

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
lock = Lock()

INITIAL_STATE = {
    "campaign": {
        "brand": "Running Shoe Brand (challenger, not Nike/Adidas/HOKA)",
        "problem": "People aged 25-40 own running shoes but don't run. They intend to start but never do.",
        "current_approach": "Performance features, speed stats, elite athlete endorsements",
        "goal": "Get non-runners to take their first run and associate the brand with that moment",
        "channels": "Instagram, TikTok, YouTube"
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
        "fear":         {"alive": True},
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
