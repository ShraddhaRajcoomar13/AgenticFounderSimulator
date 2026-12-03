# Agentic Founder Sim (`agentic-founder-sim`)

[![AI Engineering](https://img.shields.io/badge/AI%20Engineering-Multi--Agent%20Systems-blueviolet?style=for-the-badge)](https://github.com)
[![LLM Orchestration](https://img.shields.io/badge/LLM%20Orchestration-OpenAI%20API-412991?style=for-the-badge&logo=openai&logoColor=white)](https://github.com)
[![Multimodal Voice](https://img.shields.io/badge/Multimodal%20AI-STT%20%26%20TTS%20Pipelines-00A8E8?style=for-the-badge)](https://github.com)
[![Static Analysis](https://img.shields.io/badge/Developer%20Tooling-Python%20AST%20Mapper-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://github.com)
[![FinOps & Cloud](https://img.shields.io/badge/Cloud%20Architecture-FinOps%20%26%20Scaling-FF9900?style=for-the-badge)](https://github.com)
[![Interactive Simulation](https://img.shields.io/badge/Engine-Pygame%20UI-2EA44F?style=for-the-badge)](https://github.com)

> **Multimodal AI Engineering & Startup Simulation Engine.** Built with Python, Pygame, OpenAI LLMs, and real-time Speech-to-Text/TTS pipelines—featuring autonomous roleplay agents for system architecture reviews, 11 PM production incident triage, code vulnerability auditing, and live VC pitch negotiations. Includes a custom AST-based static code analysis mapper.

---

## Core AI & Software Engineering Capabilities

* **Multi-Agent Persona & State Orchestration:** Designed specialized system prompts, structured JSON output parsers, and stateful conversation histories for distinct domain agents (Principal Architect, On-Call Production Intern, AppSec Code Auditor, and Venture Capital Partner).
* **Real-Time Multimodal Voice Pipeline:** Integrated low-latency microphone capture (`SpeechRecognition`) with ambient noise calibration and offline neural/system synthesis (`pyttsx3`) for hands-free conversational simulation loops.
* **AST-Powered Repository Intelligence (`repo_map.py`):** Built a custom static code analyzer leveraging Python's `ast` module to traverse codebases, extract module docstrings, infer module responsibilities, index symbols/line ranges, and map control-flow call graphs into a token-efficient `REPO_MAP.md` for AI coding agents.
* **Cloud Infrastructure & FinOps Modeling:** Implemented a real-time capacity planning and cost-projection engine calculating compute, storage, egress, database, and caching expenses across MAU growth scenarios.

---

## Interactive Simulation Modules

| Module | Engineering Domain | Technical Highlights |
| :--- | :--- | :--- |
| **System Architecture Studio** | Distributed Systems & Design | Interactive stack selection (Frontend, Backend, Database, Cache, Auth, Queue) evaluated in real time via voice/text by an AI Architecture Reviewer. |
| **11 PM Incident War Room** | Site Reliability Engineering (SRE) | Live voice/transcript triage simulation with an AI junior engineer during a simulated production outage, conditioned on your chosen architecture. |
| **AppSec Vulnerability Lock** | Application Security & Auditing | Interactive syntax-highlighted code editor where users diagnose payload vulnerabilities and submit remediation strategies for structured JSON grading. |
| **Cloud FinOps Calculator** | Cloud Economics & Scaling | Real-time resource utilization and monthly burn estimator with automated 10x traffic surge stress-testing and cost threshold alerts. |
| **Geoid VC Pitch Arena** | Negotiation & Executive Comms | Timed, multi-phase pitch and Q&A simulator featuring automated offer detection (`detect_investor_offer`), counter-offer negotiation, and rubric-based scoring. |

---

## Repository Structure

```text
├── pygame/
│   └── test.py          # Main multimodal Pygame simulation engine & AI agent loops
├── repo_map.py          # AST-based static analysis tool generating REPO_MAP.md
├── REPO_MAP.md          # Auto-generated symbol directory, line index, and call graph
└── .gitignore           # Environment, cache, and runtime artifact exclusions
```

---

## Quickstart

### 1. Prerequisites
* Python 3.10+
* Microphone access (for Speech-to-Text modules)
* An OpenAI API key

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/<your-username>/agentic-founder-sim.git
cd agentic-founder-sim

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install core dependencies
pip install pygame openai SpeechRecognition pyttsx3 pyaudio
```

### 3. Configuration & Execution
Set your OpenAI API key as an environment variable:
```bash
export OPENAI_API_KEY="your-api-key-here"  # Windows PowerShell: $env:OPENAI_API_KEY="your-api-key-here"
```

Run the simulation:
```bash
python pygame/test.py
```

*(Optional)* Regenerate the AST Repository Discovery Map after modifying source files:
```bash
python repo_map.py
```

---

## Technical Architecture Notes

* **Deterministic Guardrails + LLM Flexibility:** Combines deterministic regex/heuristic extractors (e.g., offer detection, numeric input sanitization, timer enforcement) with LLM reasoning to ensure reliable UI state transitions.
* **Agent-Friendly Codebase Indexing:** `repo_map.py` demonstrates context-engineering best practices by compressing thousands of lines of source code into a structured directory of signatures, line numbers, and execution flows.
