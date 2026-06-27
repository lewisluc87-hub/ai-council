import anthropic
import json
import os
from pathlib import Path
from datetime import datetime

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-6"
PROMPTS_DIR = Path(__file__).parent / "prompts"
SESSIONS_DIR = Path(__file__).parent.parent / "sessions"
SESSIONS_DIR.mkdir(exist_ok=True)

AGENT_NAMES = ["strategy", "marketing", "finance", "product", "risk"]
AGENT_COLORS = {
    "strategy": "\033[94m",   # blue
    "marketing": "\033[92m",  # green
    "finance": "\033[93m",    # yellow
    "product": "\033[95m",    # magenta
    "risk": "\033[91m",       # red
    "moderator": "\033[96m",  # cyan
    "decision": "\033[97m",   # white
}
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


def load_prompt(agent: str) -> str:
    path = PROMPTS_DIR / f"{agent}.md"
    return path.read_text()


def call_claude(system: str, user: str, max_tokens: int = 1000) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": user}],
        system=system,
    )
    return response.content[0].text


def parse_json_response(text: str) -> dict:
    # Strip markdown code blocks if present
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()
    return json.loads(text)


def print_header(title: str):
    width = 60
    print(f"\n{BOLD}{'─' * width}{RESET}")
    print(f"{BOLD}  {title}{RESET}")
    print(f"{BOLD}{'─' * width}{RESET}")


def print_agent(name: str, content: str):
    color = AGENT_COLORS.get(name, "")
    print(f"\n{color}{BOLD}[ {name.upper()} ]{RESET}")
    print(f"{DIM}{content}{RESET}")


def step_intake(question: str, context: str) -> dict:
    print_header("STEP 1 — MODERATOR: INTAKE & ROUTING")
    system = load_prompt("moderator")
    user = f"Question: {question}\n\nContext: {context}" if context else f"Question: {question}"
    response = call_claude(system, f"ROLE 1 — INTAKE\n\n{user}")
    result = parse_json_response(response)
    color = AGENT_COLORS["moderator"]
    print(f"\n{color}{BOLD}[ MODERATOR — INTAKE ]{RESET}")
    print(f"  Reframed: {result.get('reframed_question', question)}")
    print(f"  Agents:   {', '.join(result.get('relevant_agents', AGENT_NAMES))}")
    if result.get('clarifying_questions'):
        print(f"\n{BOLD}  Clarifying questions:{RESET}")
        for q in result['clarifying_questions']:
            print(f"  → {q}")
    return result


def step_memos(intake: dict, question: str, context: str) -> dict:
    print_header("STEP 2 — AGENT MEMOS")
    reframed = intake.get("reframed_question", question)
    relevant = intake.get("relevant_agents", AGENT_NAMES)
    ctx = intake.get("context", context)
    memos = {}
    for agent in relevant:
        system = load_prompt(agent)
        user = f"Question for the council: {reframed}\n\nContext: {ctx}"
        memo = call_claude(system, user, max_tokens=600)
        memos[agent] = memo
        print_agent(agent, memo)
    return memos


def step_debate(memos: dict, intake: dict) -> dict:
    print_header("STEP 3 — DEBATE & CHALLENGES")
    reframed = intake.get("reframed_question", "")
    challenges = {}
    for agent, memo in memos.items():
        other_memos = "\n\n".join(
            f"[{a.upper()}]: {m}" for a, m in memos.items() if a != agent
        )
        system = load_prompt(agent)
        user = (
            f"You have written your memo. Now review what the other agents said and challenge "
            f"any points you disagree with. Be specific and direct.\n\n"
            f"Original question: {reframed}\n\n"
            f"Your memo: {memo}\n\n"
            f"Other agent memos:\n{other_memos}\n\n"
            f"Write 2-3 sentences challenging the weakest point from another agent's memo. "
            f"Start with the agent name you're challenging."
        )
        challenge = call_claude(system, user, max_tokens=300)
        challenges[agent] = challenge
        print_agent(agent, challenge)
    return challenges


def step_synthesis(memos: dict, challenges: dict, intake: dict) -> dict:
    print_header("STEP 4 — MODERATOR: SYNTHESIS")
    all_content = "\n\n".join(
        f"[{a.upper()} MEMO]: {m}\n[{a.upper()} CHALLENGE]: {challenges.get(a, '')}"
        for a, m in memos.items()
    )
    system = load_prompt("moderator")
    user = f"ROLE 2 — SYNTHESIS\n\nOriginal question: {intake.get('reframed_question', '')}\n\n{all_content}"
    response = call_claude(system, user, max_tokens=1200)
    result = parse_json_response(response)
    color = AGENT_COLORS["moderator"]
    print(f"\n{color}{BOLD}[ MODERATOR — SYNTHESIS ]{RESET}")
    print(f"\n  {BOLD}Agreements:{RESET}")
    for a in result.get("agreements", []):
        print(f"  ✓ {a}")
    print(f"\n  {BOLD}Disagreements:{RESET}")
    for d in result.get("disagreements", []):
        print(f"  ✗ {d}")
    print(f"\n  {BOLD}Synthesis:{RESET}")
    print(f"  {result.get('synthesis', '')}")
    return result


def step_decision(memos: dict, challenges: dict, synthesis: dict, intake: dict) -> dict:
    print_header("STEP 5 — DECISION AGENT: FINAL RECOMMENDATION")
    all_memos = "\n\n".join(f"[{a.upper()}]: {m}" for a, m in memos.items())
    all_challenges = "\n\n".join(f"[{a.upper()} challenge]: {c}" for a, c in challenges.items())
    system = load_prompt("decision")
    user = (
        f"Question: {intake.get('reframed_question', '')}\n\n"
        f"AGENT MEMOS:\n{all_memos}\n\n"
        f"DEBATE:\n{all_challenges}\n\n"
        f"MODERATOR SYNTHESIS:\n{synthesis.get('synthesis', '')}"
    )
    response = call_claude(system, user, max_tokens=800)
    result = parse_json_response(response)
    color = AGENT_COLORS["decision"]
    conf = result.get("confidence", "MEDIUM")
    conf_color = "\033[92m" if conf == "HIGH" else "\033[93m" if conf == "MEDIUM" else "\033[91m"
    print(f"\n{color}{BOLD}[ DECISION AGENT ]{RESET}")
    print(f"\n  {BOLD}RECOMMENDATION:{RESET} {result.get('recommendation', '')}")
    print(f"\n  {BOLD}Reasons:{RESET}")
    for r in result.get("reasons", []):
        print(f"  → {r}")
    print(f"\n  {BOLD}Strongest counter-argument:{RESET}")
    print(f"  {result.get('strongest_counter', '')}")
    print(f"\n  {BOLD}Confidence:{RESET} {conf_color}{conf}{RESET} — {result.get('confidence_reason', '')}")
    print(f"\n  {BOLD}Next action:{RESET} {result.get('next_action', '')}")
    return result


def save_session(question: str, context: str, memos: dict, challenges: dict, synthesis: dict, decision: dict):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = SESSIONS_DIR / f"session_{timestamp}.md"
    lines = [
        f"# AI Council Session — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"\n## Question\n{question}",
    ]
    if context:
        lines.append(f"\n## Context\n{context}")
    lines.append("\n## Agent Memos")
    for agent, memo in memos.items():
        lines.append(f"\n### {agent.title()}\n{memo}")
    lines.append("\n## Debate")
    for agent, challenge in challenges.items():
        lines.append(f"\n### {agent.title()} challenges\n{challenge}")
    lines.append(f"\n## Synthesis\n{synthesis.get('synthesis', '')}")
    lines.append(f"\n## Decision\n**Recommendation:** {decision.get('recommendation', '')}")
    lines.append(f"\n**Confidence:** {decision.get('confidence', '')} — {decision.get('confidence_reason', '')}")
    lines.append(f"\n**Next action:** {decision.get('next_action', '')}")
    filename.write_text("\n".join(lines), encoding="utf-8")
    return filename


def run_council(question: str, context: str = ""):
    print(f"\n{BOLD}╔══════════════════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}║              AI COUNCIL — SESSION START                  ║{RESET}")
    print(f"{BOLD}╚══════════════════════════════════════════════════════════╝{RESET}")
    print(f"\n{DIM}Question: {question}{RESET}")
    if context:
        print(f"{DIM}Context:  {context}{RESET}")

    # Step 1 — Intake
    intake = step_intake(question, context)

    # Handle clarifying questions
    if intake.get("clarifying_questions") and not intake.get("question_clear", True):
        print(f"\n{BOLD}The moderator needs clarification before proceeding.{RESET}")
        answers = []
        for q in intake["clarifying_questions"]:
            answer = input(f"\n  → {q}\n  Your answer: ")
            answers.append(f"Q: {q}\nA: {answer}")
        context = context + "\n\nClarifications:\n" + "\n\n".join(answers) if context else "\n\nClarifications:\n" + "\n\n".join(answers)
        intake = step_intake(question, context)

    # Step 2 — Memos
    memos = step_memos(intake, question, context)

    # Step 3 — Debate
    challenges = step_debate(memos, intake)

    # Step 4 — Synthesis
    synthesis = step_synthesis(memos, challenges, intake)

    # Step 5 — Decision
    decision = step_decision(memos, challenges, synthesis, intake)

    # Save session
    session_file = save_session(question, context, memos, challenges, synthesis, decision)

    print(f"\n{BOLD}{'─' * 60}{RESET}")
    print(f"{DIM}Session saved → {session_file}{RESET}")
    print(f"{BOLD}{'─' * 60}{RESET}\n")
