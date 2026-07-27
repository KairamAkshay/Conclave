<div align="center">

  <img src="docs/images/conclave_dashboard.png" alt="Conclave Header Banner" width="100%" style="border-radius: 12px; margin-bottom: 16px;" />

  <h1>🛡️ CONCLAVE — The Multi-Model Local AI Council</h1>

  <p><b>The Ultimate Local-First Multi-Agent Orchestration Platform.</b><br><i>Where Local Models Assemble to Deliberate, Debate, Critique, and Solve Complex Engineering Challenges on Your Machine.</i></p>

  <p>
    <a href="#-visual-tour--interface-breakdown">Visual Tour</a> •
    <a href="#-chapter-i-the-epic-chronicles-of-conclave-the-lore">Adventure Story</a> •
    <a href="#-chapter-ii-deep-character-specifications--guild-roster">Characters & Agents</a> •
    <a href="#-chapter-iii-hardware-capability-scorer--model-matrix">Hardware Scorer</a> •
    <a href="#-chapter-vii-installation--battle-setup-guide">Getting Started</a> •
    <a href="#-chapter-x-contributing--open-source">Contributing</a>
  </p>

</div>

---

## 📸 Visual Tour & Interface Breakdown

Conclave provides a sleek, modern, glassmorphic Control Plane for managing local intelligence on host hardware:

### 1. 🎛️ Mission Control Dashboard
![Conclave Mission Control Dashboard](docs/images/conclave_dashboard.png)

* **Real-Time Hardware Benchmarking**: Calculates host **AI Capability Score** (0–100 scale) based on CPU cores, GPU VRAM, RAM headroom, and CUDA support.
* **Model Inventory**: Detects installed Ollama models and monitors memory allocations.
* **Quick Actions**: Instant access to Hardware Scans, Model Marketplace downloads, Council Deliberation, and Benchmarks.
* **System Status Monitors**: Live health telemetry for Conclave API, SQLite Database, and Ollama service.

---

### 2. 🏛️ AI Council Deliberation Workbench
![AI Council Deliberation Interface](docs/images/conclave_council.png)

* **Interactive Task Workbench**: Submit complex tasks, multi-file code refactors, or security queries.
* **Pipeline Mode Badge**: Displays active dynamic pipeline mode (`SINGLE`, `PARTIAL`, `FULL`, `CRITICAL`).
* **Deliberation Timeline**: Real-time explainability panel tracking stage events (Decision Engine -> Token Economy -> Expert Selection -> Ollama Generation -> Final Synthesis & Latency).

---

### 3. 💬 Interactive Workspace & Session Manager
![Conclave Workspace Interface](docs/images/conclave_workspace.png)

* **Multi-Turn Chat Sessions**: Launch and manage multiple concurrent conversation threads.
* **Dynamic Model Picker**: Hot-swap active models (`qwen2`, `llama3.2`, `deepseek-r1`) on the fly.
* **Council Profiles**: Activate specialized expert profiles (`Researcher`, `Coder`, `Security Auditor`) for targeted multi-model reasoning.

---

## 📜 Chapter I: The Epic Chronicles of Conclave (The Lore)

### 🌍 The Realm of Local Silicon
Deep within host machines, bound by physical copper traces and silicon gates, lies the **Realm of Local Silicon**. For years, developers summoned a single lone warrior — a solitary local LLM running in isolation. 

When fighting small goblins such as formatting JSON, renaming variables, or writing basic boilerplate, this lone warrior was victorious. 

However, darkness fell upon the land: **The Demon King of Complex Tasks**.

```
                           THE DEMON KING OF COMPLEX TASKS
                     ┌─────────────────────────────────────────┐
                     │ • Multi-File Architecture Redesigns    │
                     │ • Concurrency Deadlocks & Race Errors   │
                     │ • Zero-Day Security Vulnerabilities     │
                     │ • Edge-Case Algorithm Implementations  │
                     └────────────────────┬────────────────────┘
                                          │
                                          ▼
                         ┌─────────────────────────────────┐
                         │   THE LONE LOCAL MODEL FAILS    │
                         │ (Context Exhaustion, Hallucination,│
                         │     Memory Loss, Fatal Traps)   │
                         └─────────────────────────────────┘
```

When a single model attempts to conquer a massive multi-dimensional quest alone:
1. **Context Fatigue Sets In**: It forgets earlier requirements as prompt length grows.
2. **Tunnel Vision & Blind Spots**: It latches onto its initial output, missing subtle flaws.
3. **Echo Chamber Fallacy**: It cannot critique its own logic objectively.
4. **Cloud Betrayal**: Calling remote cloud titans leaks sensitive code across borders and incurs high subscription taxes.

### ⚔️ The Summoning of The Conclave
To save the realm, ancient silicon masters forged **CONCLAVE** — a local multi-agent council of specialized AI champions operating **100% offline** via **Ollama**. 

Instead of forcing one model to do everything, Conclave breaks the quest down. It assigns distinct roles, system prompt constitutions, temperatures, and model parameters to specialized heroes who sit at the **Round Table of Silicon**.

```
                   ┌───────────────────────────────────────────────────────────┐
                   │                 LORD COMMANDER (User Query)              │
                   └─────────────────────────────┬─────────────────────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │  THE DECISION ENGINE    │ (Scouts Threat Level)
                                    └────────────┬────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │  THE TOKEN ECONOMY      │ (Quartermaster / VRAM)
                                    └────────────┬────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │   THE GRAND PLANNER     │ (Decomposes Quest)
                                    └────────────┬────────────┘
                                                 │
                   ┌─────────────────────────────┼─────────────────────────────┐
                   │                             │                             │
                   ▼                             ▼                             ▼
        ┌────────────────────┐        ┌────────────────────┐        ┌────────────────────┐
        │  THE ARCANE CODER  │        │ THE PALADIN GUARD  │        │ THE SCHOLAR SCRIBE │
        │  (Coding Expert)   │        │ (Security Expert)  │        │ (Research Expert)  │
        └──────────┬─────────┘        └──────────┬─────────┘        └──────────┬─────────┘
                   │                             │                             │
                   └─────────────────────────────┼─────────────────────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │   DEVIL'S ADVOCATE      │ (Cynical Inquisitor)
                                    └────────────┬────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │     THE HIGH JUDGE      │ (Weighs & Synthesizes)
                                    └────────────┬────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │   THE REALM GUARDIAN    │ (Quality Audit & Shield)
                                    └────────────┬────────────┘
                                                 │
                                                 ▼
                                    ┌─────────────────────────┐
                                    │    ROYAL SYNTHESIZER    │ (Delivers Final Victory)
                                    └─────────────────────────┘
```

---

## 🧙‍♂️ Chapter II: Deep Character Specifications & Guild Roster

Each agent in Conclave has a distinct personality, system prompt constitution, input/output schema, and recommended local model.

### 1. 🔍 The Scout — Decision Engine
* **Title**: Chief Intelligence Officer & Reconnaissance Scout
* **Class**: Heuristic Analyzer
* **Lore**: Standing at the watchtower, the Scout inspects every incoming query before any model consumes VRAM.
* **Responsibilities**:
  - Classifies domain (`software`, `security`, `research`, `vision`, `general`).
  - Estimates task complexity (`simple`, `moderate`, `complex`).
  - Assesses risk (`low`, `medium`, `high`, `critical`).
  - Computes **Intelligence Level** (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).

---

### 2. 🎒 The Quartermaster — Token Economy Engine
* **Title**: Master of Supplies & VRAM Allocator
* **Class**: Resource Steward
* **Lore**: Guarding the host machine's memory banks, the Quartermaster ensures the Council never crashes the system with Out-Of-Memory (OOM) errors.
* **Responsibilities**:
  - Checks available hardware (VRAM GB, RAM GB, CUDA cores).
  - Determines token budget and optimal batching.
  - Configures **Pipeline Mode**: `single`, `partial`, `full`, or `critical`.

---

### 3. 🗺️ The Grand Strategist — Planner Agent (`PlannerAgent`)
* **Title**: Architect of Battles
* **Class**: Task Decomposer
* **Recommended Model**: `llama3.2:3b` or `qwen2.5:7b`
* **Lore**: The Planner takes amorphous user instructions and converts them into precise sub-quests.

---

### 4. ⚔️ The Guild of Specialized Experts (`ExpertRunner`)

* **💻 The Arcane Coder (`coding_expert`)**: Master of algorithms, syntax, refactoring, and clean architecture (`0.2` temp).
* **🛡️ The Paladin Guard (`security_expert`)**: Scans code for OWASP Top 10 vulnerabilities, memory leaks, and injection risks (`0.3` temp).
* **📚 The Scholar Scribe (`research_expert`)**: Gathers academic literature, system patterns, and historical evidence (`0.5` temp).
* **👁️ The Visionary Scout (`vision_expert`)**: Parses visual UI mockups, architecture diagrams, and code screenshots (`0.4` temp).

---

### 5. 🗡️ The Devil's Advocate — The Inquisitor (`DevilsAdvocateRunner`)
* **Title**: The Cynical Anti-Hero & Chief Critic
* **Recommended Model**: `deepseek-r1:8b` or `llama3.2:3b` (`0.8` temp)
* **Lore**: Refuses to accept expert solutions at face value. Actively tries to break proposals by finding race conditions, missing null checks, edge cases, and architectural flaws.

---

### 6. ⚖️ The High Judge (`JudgeRunner`)
* **Title**: Supreme Arbitrator of the Round Table
* **Recommended Model**: `deepseek-r1:8b` or `qwen2.5:7b` (`0.3` temp)
* **Lore**: Listens to the experts' proposed solutions and the Devil's Advocate's harsh critique. Weighs evidence objectively, resolves conflicting opinions, and computes a numerical **Confidence Score** (0.0 - 1.0).

---

### 7. 🛡️ The Realm Guardian (`GuardianAgent`)
* **Title**: Warden of Quality & Safety
* **Recommended Model**: `llama3.2:3b`
* **Lore**: Evaluates the Judge's synthesis before it is released to the user. Validates quality score and safety compliance.

---

### 8. ✍️ The Royal Synthesizer (`_run_synthesizer`)
* **Title**: Master Wordsmith
* **Recommended Model**: `llama3.2:3b` or `qwen2.5:7b` (`0.4` temp)
* **Lore**: Takes the Judge's technical verdict and formats it into publication-ready GitHub Flavored Markdown with clean code blocks.

---

## 💻 Chapter III: Hardware Capability Scorer & Model Matrix

Conclave features an automated **Hardware Capability Scorer** (`app/services/capability_scorer.py`) that benchmarks host hardware on startup:

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                        HARDWARE CAPABILITY SCORER MATRIX                      │
├──────────────┬────────────────┬──────────────────────────┬────────────────────┤
│ TIER         │ SCORE RANGE    │ RECOMMENDED MODELS       │ MAX MODEL SIZE GB  │
├──────────────┼────────────────┼──────────────────────────┼────────────────────┤
│ Minimal      │ 0.0 - 29.9     │ llama3.2:1b, qwen2.5:1.5b│ <= 2.5 GB          │
│ Basic        │ 30.0 - 49.9    │ llama3.2:3b, phi3:mini   │ <= 4.5 GB          │
│ Capable      │ 50.0 - 69.9    │ qwen2.5-coder:7b, r1:8b  │ <= 8.5 GB          │
│ Powerful     │ 70.0 - 89.9    │ mistral-nemo:12b, qwen:14b│ <= 16.0 GB         │
│ Extreme      │ 90.0 - 100.0   │ llama3:70b, qwen2.5:72b  │ > 16.0 GB          │
└──────────────┴────────────────┴──────────────────────────┴────────────────────┘
```

---

## 🛠️ Chapter VII: Installation & Battle Setup Guide

### System Requirements
- **OS**: Windows 10/11, macOS, or Linux.
- **Node.js**: v18.0.0 or higher.
- **Python**: v3.10.0 or higher.
- **Ollama**: Download from [ollama.com](https://ollama.com).

### 1. Launch Ollama & Pull Initial Models
```bash
ollama serve

# Pull recommended model
ollama pull llama3.2:3b
```

### 2. Configure & Start Backend
```bash
cd conclave/backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
python -m pip install -r requirements.txt

# Launch FastAPI application
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 3. Configure & Start Frontend
```bash
cd conclave/frontend

# Install node dependencies
npm install

# Start Next.js Turbopack dev server
npm run dev
```

### 4. Open Workbench
Open your browser and navigate to **[http://localhost:3000](http://localhost:3000)**.

---

## 🤝 Chapter X: Contributing & Open Source

We welcome all knights, wizards, and code masters of the open-source community to join **The Conclave**! 

Whether you want to:
- 🧙‍♂️ **Create a New Custom Expert Agent** (e.g., Database Tuning, Embedded Rust, Bio-informatics)
- 🚀 **Add New Provider Integrations** or local runtime bindings
- 🎨 **Enhance the UI/UX Dashboard** or add visual benchmarks
- 🐛 **Report bugs, optimize VRAM allocation, or submit feature ideas**

**Feel free to contribute!** Fork the repo, open issues, and submit pull requests anytime!

### How to Contribute:
1. **Fork the Repository** on [GitHub](https://github.com/KairamAkshay/Conclave).
2. **Create your Feature Branch**: `git checkout -b feature/my-legendary-expert`.
3. **Commit your Changes**: `git commit -m 'feat: add new Kubernetes Expert Agent'`.
4. **Push to the Branch**: `git push origin feature/my-legendary-expert`.
5. **Open a Pull Request** and join the Council!

---

## 📜 Chapter IX: License & Philosophy

Conclave is built on the core belief of **Local AI Supremacy**:
1. **Complete Data Sovereignty**: Your prompts, codebases, and secrets never leave your local machine.
2. **Multi-Agent Deliberation beats Brute-Force Size**: A council of small 3B–8B models debating and critiquing produces higher accuracy than a single un-critiqued giant model.
3. **Hardware Efficiency**: Intelligently scales execution mode based on physical GPU/RAM capabilities.

*May your VRAM remain cold, your latency low, and your council responses wise!*
