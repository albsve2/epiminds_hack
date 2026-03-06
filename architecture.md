# Waddle Architecture Document

Waddle: many voices, one campaign. Implies harmony emerging from disagreement. An AI multi-agent system designed to analyze a given product description through various expert personas and synthesize the findings into actionable, channel-specific creative marketing briefs.

## System Overview

The system consists of two primary components:
1. **Frontend**: A Web Client built with modern JavaScript tooling (Vite, TailwindCSS) used to interact with the FastAPI. 
2. **Backend**: A multi-threaded, agentic Python application exposing a REST API via **FastAPI** to provide a swarm of AI agents.

### Architecture Principles
- **Flat topology**: Agents are peers, not a dependency chain; each agent thread can run independently and write to its own whiteboard section.
- **Robust by design**: Runs tolerate missing/disabled agents (for example via `SWARM_DISABLED_AGENTS`) because each contribution is isolated and optional to the global insight set.
- **Whiteboard-first coordination**: Agents coordinate only through a shared Markdown whiteboard, which avoids tight coupling and keeps failure domains local.

## Component Breakdown

### 1. API Service (`api.py`)
- **FastAPI** is used to provide the REST API.
- The primary endpoint `POST /run` acts as the entry point for starting a "swarm" session.
- Handles API request validation and error propagation (e.g., timeout mapping).
- Optionally returns detailed intermediate agent sections if requested.
- Exposes `GET /run-status` for frontend/client polling to track real-time agent completion and stream intermediate section text.

### 2. Swarm Orchestrator (`main.py`)
- Handles the concurrent execution of multiple AI agents for a single run request.
- Can be run as a standalone CLI application, providing terminal-based monitoring.
- Manages thread lifecycle for each agent.
- Provides thread safety so multiple runs can't corrupt the global state (orchestrates concurrent requests through locks).
- Manages real-time state via a `core/run_status.json` file to allow seamless polling of execution progress and text outputs.

### 3. State Management: The Shared Whiteboard (`shared_whiteboard.py`)
- Employs a **Blackboard architectural pattern**. Agents do not communicate directly with each other; instead, they read from and write to a shared Markdown file acting as a whiteboard.
- Section isolation means one failing/disabled agent does not block other agents from reading/writing their own sections.

### 4. LLM Client (`claude_client.py`)
- A lightweight wrapper around the `anthropic` Python SDK.
- Handles interactions with the **Claude** models (specifically `claude-haiku-4-5-20251001`), including stripping markdown artifacts from LLM responses and enforcing rigid JSON structures.
- Supports both strict JSON parsing for structured agents and plain-text passthrough for direct script outputs.

### 5. Agents (`agents/`)
The AI agents are implemented as long-running threads that poll the state of the whiteboard. They generally sleep, read the state, perform an LLM call when their criteria are met, and write their results back to the board.

Runtime agent list (one-line each):
- `cultural`: Adds market and culture-specific context, norms, and signals to the whiteboard.
- `behavioral`: Extracts behavior patterns, friction points, and user decision triggers.
- `neuroscience`: Frames insights through attention, reward, memory, and cognitive bias.
- `sociologist`: Maps group dynamics, identity effects, and social proof mechanisms.
- `linguist`: Proposes language framing, tone cues, and phrase-level persuasion choices.
- `contrarian`: Challenges consensus by writing intentionally opposing strategic angles.
- `fear`: Surfaces anxiety/risk-driven motivators and protective messaging opportunities.
- `meta`: Audits overall strategy coherence and identifies blind spots across perspectives.
- `youtube_tiktok`: Generates short-form platform-native hooks and distribution ideas.
- `video_script`: Converts insights into practical script direction and narrative beats.
- `contradiction`: Detects conflicts between agent outputs and writes explicit paradoxes/tradeoffs.
- `synthesizer`: Provides channel briefs from all available whiteboard sections.

Notes:
- Any agent can be disabled without collapsing the architecture.

