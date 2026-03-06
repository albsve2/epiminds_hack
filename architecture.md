# Waddle Architecture Document

Waddle: many voices, one campaign. Implies harmony emerging from disagreement. An AI multi-agent system designed to analyze a given product description through various expert personas and synthesize the findings into actionable, channel-specific creative marketing briefs.

## System Overview

The system consists of two primary components:
1. **Frontend**: A Web Client built with modern JavaScript tooling (Vite, TailwindCSS) used to interact with the FastAPI. 
2. **Backend**: A multi-threaded, agentic Python application exposing a REST API via **FastAPI** to orchestrate the swarm of AI agents.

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
- For each run, a temporary copy of a template whiteboard (`core/shared_whiteboard.md`) is created and assigned as the active workspace.
- **Thread Safety**: Access to the whiteboard is protected by a global `threading.RLock`.
- Each agent targets specific sections in the Markdown file, delineated by HTML comment markers (e.g., `<!-- START_AGENT_CULTURAL_INSIGHTS -->`).

### 4. LLM Client (`claude_client.py`)
- A lightweight wrapper around the `anthropic` Python SDK.
- Handles interactions with the **Claude** models (specifically `claude-haiku-4-5-20251001`), including stripping markdown artifacts from LLM responses and enforcing rigid JSON structures.
- Supports both strict JSON parsing for structured agents and plain-text passthrough for direct script outputs.

### 5. Agents (`agents/`)
The AI agents are implemented as long-running threads that poll the state of the whiteboard. They generally sleep, read the state, perform an LLM call when their criteria are met, and write their results back to the board.

There are three tiers of agents:
1. **Insight Agents (10 Agents)**: 
   - These agents act as independent domain experts (`behavioral`, `cultural`, `neuroscience`, `sociologist`, `linguist`, `competitor/contrarian`, `fear`, `meta`, `youtube_tiktok`, `video_script`).
   - They execute concurrently as soon as the swarm is launched to provide multidisciplinary observations.
2. **Contradiction Agent**: 
   - A secondary-level agent that observes the outputs of the Insight Agents to extract conceptual conflicts or paradoxes.
3. **Synthesizer Agent**: 
   - The final stage of the application.
   - It polls the whiteboard state and waits until all 10 Insight Agents and the Contradiction Agent have finished contributing.
   - It then leverages all the accumulated context to generate the final creative briefs for Facebook, Instagram, and a visual poster.
   - Once the Synthesizer writes its result, `is_done()` is evaluated as true, resulting in the successful completion of the global run loop.

## Control Flow of a Swarm Run

1. **Initialization:** The user submits a product description via `POST /run` (or the CLI).
2. **Setup:** The orchestrator creates a temporary copy of the shared whiteboard markdown and overrides the global workspace.
3. **Startup:** Threads are spawned for all 12 agents simultaneously.
4. **Execution Stage 1 (Insights):** The 10 insight agents independently query Claude and write their conclusions into their respective designated sections in the whiteboard file.
5. **Execution Stage 2 (Contradiction):** The contradiction agent analyzes the findings (potentially while Stage 1 is still ongoing or wrapping up, depending on its internal logic) and reports conflicting viewpoints.
6. **Execution Stage 3 (Synthesis):** The synthesizer detects that all prerequisite sections are populated with content (JSON payloads or text scripts). It reads the whole board, invokes Claude one last time to produce the marketing briefs, and writes its output out.
7. **Cleanup:** The main run loop detects that the `is_done()` condition is met. Threads are joined, results are gathered, and the temporary whiteboard file is destroyed. The API returns the payload.
