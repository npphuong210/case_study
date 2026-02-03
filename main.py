from enum import Enum
from typing import Optional
from datetime import date
import json
from pydantic import BaseModel, Field, ValidationError

class Action(str, Enum):
    SEND_MESSAGE = "SEND_MESSAGE"
    WAIT = "WAIT"
    ESCALATE = "ESCALATE"
    STOP = "STOP"


class TaskInput(BaseModel):
    client_id: str
    document_type: str
    due_date: date

    follow_up_count: int = Field(ge=0)
    last_client_reply: Optional[str] = None

    document_status: str # missing | received | disputed | closed


class AgentOutput(BaseModel):
    action: Action
    confidence_score: float = Field(ge=0.0, le=1.0) # 0.0 - 1.0
    reasoning: str
    message_draft: Optional[str] = None


def mock_llm_generate_message(document_type: str) -> str:
    """
    Mocked LLM call.
    In real usage, this would be replaced by an actual LLM call.
    """
    return (
        f"Hi, just a gentle reminder to share the {document_type} "
        f"when convenient. Please let us know if you have any questions."
    )


def document_chasing_agent(task: TaskInput) -> AgentOutput:
    """
    Minimal, defensive agent loop.
    Biases toward STOP or ESCALATE over SEND.
    """

    # 0. Validate known document status defensively
    normalized_status = task.document_status.lower().strip()
    if normalized_status not in {"missing", "received", "disputed", "closed"}:
        return AgentOutput(
            action=Action.ESCALATE,
            confidence_score=0.40,
            reasoning="Unrecognized document_status; requires human review.",
            message_draft=None
        )

    # 1. Terminal states
    if normalized_status in {"received", "closed"}:
        return AgentOutput(
            action=Action.STOP,
            confidence_score=0.90,
            reasoning="Document already marked as received or task is closed.",
            message_draft=None
        )

    # 1b. Disputed state always escalates
    if normalized_status == "disputed":
        return AgentOutput(
            action=Action.ESCALATE,
            confidence_score=0.85,
            reasoning="Client is disputing the request; requires human handling.",
            message_draft=None
        )

    # 2. Not overdue yet -> wait
    if task.due_date > date.today():
        return AgentOutput(
            action=Action.WAIT,
            confidence_score=0.75,
            reasoning="Due date has not passed yet; waiting before follow-up.",
            message_draft=None
        )

    # 2. Client replied with ambiguity or dispute
    if task.last_client_reply:
        reply = task.last_client_reply.lower()
        if "stop" in reply or "unsubscribe" in reply:
            return AgentOutput(
                action=Action.STOP,
                confidence_score=0.80,
                reasoning="Client asked to stop; pausing until human review.",
                message_draft=None
            )
        if "wrong" in reply or "not mine" in reply or "who are you" in reply:
            return AgentOutput(
                action=Action.ESCALATE,
                confidence_score=0.80,
                reasoning="Client confusion or identity issue; requires human review.",
                message_draft=None
            )
        if "already sent" in reply or "sent" in reply:
            return AgentOutput(
                action=Action.ESCALATE,
                confidence_score=0.70,
                reasoning="Client claims document was already sent; requires human verification.",
                message_draft=None
            )

    # 3. Over-persistence protection
    if task.follow_up_count >= 2:
        return AgentOutput(
            action=Action.ESCALATE,
            confidence_score=0.80,
            reasoning="Maximum follow-up attempts reached with no resolution.",
            message_draft=None
        )

    # 4. First follow-up
    if task.follow_up_count == 0:
        return AgentOutput(
            action=Action.SEND_MESSAGE,
            confidence_score=0.85,
            reasoning="First follow-up for overdue document; no client reply recorded.",
            message_draft=mock_llm_generate_message(task.document_type)
        )

    # 5. Default safe behavior
    return AgentOutput(
        action=Action.WAIT,
        confidence_score=0.60,
        reasoning="Recent follow-up already sent; waiting before further action.",
        message_draft=None
    )


def handle_task_json(task_json: str) -> AgentOutput:
    """
    Defensive JSON handler for agent input.
    """
    try:
        payload = json.loads(task_json)
    except json.JSONDecodeError:
        return AgentOutput(
            action=Action.ESCALATE,
            confidence_score=0.20,
            reasoning="Invalid JSON payload; requires human review.",
            message_draft=None
        )

    try:
        task = TaskInput(**payload)
    except ValidationError:
        return AgentOutput(
            action=Action.ESCALATE,
            confidence_score=0.30,
            reasoning="Payload failed validation; requires human review.",
            message_draft=None
        )

    return document_chasing_agent(task)


if __name__ == "__main__":
    try:
        sample_json = json.dumps({
            "client_id": "CLIENT_001",
            "document_type": "Bank Statement",
            "due_date": "2026-01-15",
            "follow_up_count": 1,
            "last_client_reply": None,
            "document_status": "missing"
        })

        result = handle_task_json(sample_json)
        print(json.dumps(result.model_dump(), indent=2))

    except ValidationError as e:
        print("Invalid task input:", e)
