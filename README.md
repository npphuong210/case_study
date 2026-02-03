# Document-Chasing Agent – Minimal Case Study

## Overview

This repository contains a minimal Python implementation of a **Document-Chasing Agent** designed to support finance and accounting teams in following up with clients for overdue documents.

The agent operates as a **decision engine**, not a messaging bot.  
Its primary goal is to **standardize judgment, enforce restraint, and reduce operational and compliance risk**, while keeping humans in control by default.

The implementation focuses on clarity, safety, and auditability rather than feature completeness.

---

## Agent Responsibilities

Given a document-chasing task and recent client context, the agent evaluates the situation and recommends **one of four actions**:

- `SEND_MESSAGE` – Prepare a polite, restrained follow-up message
- `WAIT` – Take no action and reassess later
- `ESCALATE` – Hand the case to a human operator
- `STOP` – Cease further automated action

Each recommendation includes:
- A **confidence score** (0.0–1.0) to signal decision risk
- A **concise reasoning string** to support human review
- An optional **message draft** (never sent automatically)

---

## Design Principles

### 1. Human-in-the-Loop by Default
The agent does not autonomously send messages.  
All actions are recommendations intended for human review and approval.

### 2. Bias Toward Restraint
The agent is intentionally designed to:
- Prefer `WAIT` or `ESCALATE` over repeated outreach
- Enforce a hard cap on follow-up attempts
- Stop early when ambiguity or risk is detected

### 3. Explicit Boundaries
The agent does not:
- Escalate urgency or pressure
- Infer client intent or sentiment
- Modify compliance status independently
- Resolve disputes without human involvement

### 4. Minimal, Auditable State
Only explicit task state is used:
- Document status
- Follow-up count
- Due date
- Raw client reply

No inferred memory, sentiment analysis, or behavioral profiling is stored.

---

## Confidence Scores

Confidence scores are **heuristic risk signals**, not probabilistic guarantees.

They are intended to help human reviewers quickly assess:
- How clear or ambiguous the situation is
- Whether the agent’s recommendation should be overridden

Lower confidence scores intentionally bias the system toward escalation rather than action.

---

## Defensive Handling

The implementation includes defensive safeguards for:
- Invalid or malformed JSON input
- Schema validation errors (via Pydantic)
- Unknown document states
- Ambiguous or contradictory client replies
- Over-persistence risk (maximum follow-up threshold)

In all such cases, the agent escalates to a human instead of making assumptions.

---

## Mocked LLM Usage

A mocked LLM function is used solely to generate **short, neutral message drafts**.

The agent logic does not depend on LLM reasoning.  
This separation ensures:
- Deterministic decision-making
- Easy auditing
- Safe degradation if LLM output is unavailable or incorrect

---

## Deliberate Exclusions

The following features were intentionally excluded to reduce risk and complexity:

- Sentiment analysis
- Urgency or tone escalation
- Autonomous message sending
- Client behavior scoring or profiling
- Long-term or inferred memory

These exclusions reflect the belief that, in document chasing, **doing less is often safer than doing more**.

---

## Why This Is Minimal

This repository is not intended to be a production-ready system.

It is a focused demonstration of:
- Agentic judgment
- Boundary discipline
- Safe failure modes
- Operational realism in human-AI collaboration

NOTE:
This code was developed with the support of ChatGPT for research assistance and for rewriting my original content in English. All ideas, design decisions, and judgments are my own.
