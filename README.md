# AI Council

A multi-agent decision framework powered by Claude. Bring any business decision to a council of 5 specialist AI agents — they debate it and deliver a clear recommendation with confidence level and next action.

## How It Works

1. **User Input** — you ask a question or describe a decision
2. **Moderator → Intake & Routing** — clarifies the question and routes to relevant agents
3. **Agents → Independent Memos** — each specialist writes their analysis
4. **Agents → Debate & Challenges** — agents challenge each other's positions
5. **Moderator → Synthesis** — agreements, disagreements, strongest arguments
6. **Decision Agent → Final Recommendation** — clear answer, confidence level, next action
7. **Session saved** — every session saved as a dated markdown file in `/sessions`

## Agents

| Agent | Role |
|-------|------|
| **Strategy** | Long-term positioning, competitive moat, vision alignment |
| **Marketing** | Acquisition channels, messaging, conversion |
| **Finance** | Unit economics, pricing, revenue, costs |
| **Product** | Feature prioritization, UX, user needs |
| **Risk** | Blind spots, failure modes, downside scenarios |
| **Moderator** | Routes questions, synthesizes debate |
| **Decision** | Final recommendation with confidence and next action |

## Setup

```bash
# Clone the repo
git clone https://github.com/lewisluc87-hub/ai-council
cd ai-council

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_key_here

# Run
cd backend
python main.py
```

## Usage

```bash
# Interactive mode
python main.py

# Direct question
python main.py "Should I build the thumbnail generator next?"

# With context
python main.py "Should I raise my prices?" --context "Currently $12/mo Pro, $29/mo Premium. 50 free users, 3 paid."
```

## Example Output

```
╔══════════════════════════════════════════════════════════╗
║              AI COUNCIL — SESSION START                  ║
╚══════════════════════════════════════════════════════════╝

── STEP 1 — MODERATOR: INTAKE & ROUTING ──────────────────
  Reframed: Should the founder prioritize building a thumbnail 
            generator feature given current user base and resources?
  Agents:   strategy, product, marketing, finance, risk

── STEP 2 — AGENT MEMOS ──────────────────────────────────
[ STRATEGY ] ...
[ PRODUCT ] ...
[ MARKETING ] ...

── STEP 5 — DECISION AGENT: FINAL RECOMMENDATION ─────────
  RECOMMENDATION: Build it — but as a Premium-only feature in Q3
  Confidence: MEDIUM — limited user data to validate demand
  Next action: Survey your top 10 most active users this week
```

## Sessions

Every council session is saved as a markdown file in `/sessions/session_YYYY-MM-DD_HH-MM-SS.md`. Review past decisions, track your reasoning over time.

## Roadmap

- [ ] Web UI (React frontend)
- [ ] Session history browser
- [ ] Custom agent personas
- [ ] Team mode (multiple humans in the loop)
- [ ] Monetized hosted version

## License

MIT — use it, fork it, build on it.
