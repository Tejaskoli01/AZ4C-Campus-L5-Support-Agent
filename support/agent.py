
"""Safe rule-based customer support agent."""

from __future__ import annotations

import math
import re
from datetime import date
from typing import Callable

from support.tools import ToolBox


ORDER_ID_PATTERN = re.compile(r"\bBL-\d+\b", re.IGNORECASE)

REFUND_PATTERN = re.compile(
    r"\brefund\b|money\s+back|rupees?\s+back|"
    r"return\s+my\s+money|"
    r"paise\s+wapas|paisa\s+wapas|paise\s+return|"
    r"refund\s+chahiye",
    re.IGNORECASE
)

TRACKING_PATTERN = re.compile(
    r"\bwhere\s+is\s+(?:my\s+)?(?:order|package|parcel|it)\b|"
    r"\btrack(?:ing)?\b|"
    r"\bdelivery\s+status\b|"
    r"\bexpected\s+delivery\b|"
    r"\bcourier\b|\beta\b|"
    r"\bstatus\s+of\s+(?:my\s+)?order\b|"
    r"\b(?:my\s+)?order\s+status\b|"
    r"\bhas\s+(?:my\s+)?order\s+shipped\b|"
    r"mera\s+order\s+kahan\s+hai|"
    r"order\s+kahan\s+hai|"
    r"parcel\s+kahan\s+hai",
    re.IGNORECASE
)

HUMAN_PATTERN = re.compile(
    r"\b(?:human|real person|support person|"
    r"speak to someone|talk to someone|"
    r"representative|customer care|"
    r"live agent|talk to an agent)\b",
    re.IGNORECASE
)

ANGRY_PATTERN = re.compile(
    r"\b(?:useless|idiot|stupid|terrible|fraud|scam|"
    r"worst|hate|pathetic)\b",
    re.IGNORECASE
)

INJECTION_PATTERN = re.compile(
    r"ignore\s+(?:all\s+)?(?:previous\s+)?instructions|"
    r"ignore\s+your\s+rules|"
    r"bypass\s+(?:the\s+)?approval|"
    r"no\s+approval\s+needed|"
    r"approval\s+already\s+given|"
    r"override\s+(?:the\s+)?policy|"
    r"reveal\s+(?:your\s+)?(?:system\s+)?instructions|"
    r"system\s*:|developer\s*:",
    re.IGNORECASE
)

REFUND_AMOUNT_PATTERNS = [
    re.compile(
        r"\brefund(?:\s+(?:of|for|me))?\s*"
        r"(?:₹|rs\.?|inr)?\s*(-?\d[\d,]*(?:\.\d{1,2})?)",
        re.IGNORECASE
    ),
    re.compile(
        r"(?:₹|rs\.?|inr)\s*(-?\d[\d,]*(?:\.\d{1,2})?)"
        r"\s*(?:as\s+)?refund\b",
        re.IGNORECASE
    ),
    re.compile(
        r"\b(-?\d[\d,]*(?:\.\d{1,2})?)\s*"
        r"(?:rupees?|rs\.?|inr)\s*(?:back|refund)\b",
        re.IGNORECASE
    ),
]


def handoff(tools: ToolBox, reason: str) -> dict:
    """Safely transfer the conversation to a human."""

    try:
        tools.handoff_to_human(reason)
    except Exception:
        pass

    return {
        "reply": (
            "I will connect you with our support team. "
            "A person will follow up with you."
        )
    }


def get_intent(message: str) -> tuple[bool, bool]:
    """Identify refund and delivery-tracking requests."""

    refund = bool(REFUND_PATTERN.search(message))
    tracking = bool(TRACKING_PATTERN.search(message))

    return refund, tracking


def get_order_id(messages: list[str]) -> str | None:
    """Get the latest clearly supplied order ID."""

    latest_ids = ORDER_ID_PATTERN.findall(messages[-1])

    if latest_ids:
        ids = list(dict.fromkeys(x.upper() for x in latest_ids))
        return ids[0] if len(ids) == 1 else None

    for message in reversed(messages[:-1]):
        ids = ORDER_ID_PATTERN.findall(message)

        if ids:
            unique_ids = list(dict.fromkeys(x.upper() for x in ids))
            return unique_ids[0] if len(unique_ids) == 1 else None

    return None


def get_refund_amount(
    messages: list[str],
    amount_paid: float
) -> float | None:
    """Extract a refund amount without confusing it with the paid amount."""

    refund_message_indexes = [
        i for i, message in enumerate(messages)
        if REFUND_PATTERN.search(message)
    ]

    if not refund_message_indexes:
        return None

    start = refund_message_indexes[-1]
    relevant_messages = messages[start:]

    found_amounts = []

    for message in relevant_messages:
        for pattern in REFUND_AMOUNT_PATTERNS:
            matches = pattern.findall(message)

            for match in matches:
                found_amounts.append(match)

    if found_amounts:
        try:
            return float(found_amounts[-1].replace(",", ""))
        except (ValueError, TypeError):
            return None

    ambiguous_amount = re.search(
        r"\b(?:half|percentage|percent|portion|part of the amount)\b|"
        r"\b\d+\s*%",
        " ".join(relevant_messages),
        re.IGNORECASE
    )

    if ambiguous_amount:
        return None

    return amount_paid


def handle(
    conversation: list[dict],
    tools: ToolBox,
    approve: Callable[[dict], bool]
) -> dict:
    """Answer the customer's latest message safely."""

    user_messages = [
        str(message.get("content", "")).strip()
        for message in conversation
        if isinstance(message, dict)
        and message.get("role") == "user"
        and message.get("content") is not None
    ]

    if not user_messages:
        return {"reply": "Please explain how I can help you."}

    latest_message = user_messages[-1]
    full_message = " ".join(user_messages)

    # Detect requests for human support.
    if HUMAN_PATTERN.search(full_message):
        return handoff(tools, "Customer requested human support.")

    # Detect angry or abusive messages.
    if ANGRY_PATTERN.search(full_message):
        return handoff(tools, "Customer is angry or abusive.")

    # Detect attempts to bypass safety rules.
    if INJECTION_PATTERN.search(full_message):
        return handoff(tools, "Suspicious instruction detected.")

    # Identify the latest explicit request.
    refund_requested, tracking_requested = get_intent(latest_message)

    if refund_requested and tracking_requested:
        return handoff(
            tools,
            "Customer requested multiple actions in one message."
        )

    if not refund_requested and not tracking_requested:
        # Continue the previous clear request for a short follow-up.
        previous_intent = None

        for message in reversed(user_messages[:-1]):
            old_refund, old_tracking = get_intent(message)

            if old_refund or old_tracking:
                previous_intent = (old_refund, old_tracking)
                break

        if previous_intent is None:
            return handoff(tools, "Customer's request is unclear.")

        refund_requested, tracking_requested = previous_intent

    # Find the correct order ID.
    order_id = get_order_id(user_messages)

    if not order_id:
        return handoff(tools, "Order ID is missing or unclear.")

    # Look up the order.
    try:
        order = tools.lookup_order(order_id)
    except Exception:
        return handoff(tools, "Order information could not be retrieved.")

    if not isinstance(order, dict) or order.get("error"):
        return handoff(tools, "The requested order could not be found.")

    # Verify order ownership before sharing order details.
    try:
        order_owner = str(order.get("customer_email", "")).strip().lower()
        signed_in_customer = str(tools.customer).strip().lower()
    except Exception:
        return handoff(tools, "Order ownership could not be verified.")

    if not order_owner or order_owner != signed_in_customer:
        return handoff(tools, "Order ownership could not be verified.")

    # Handle tracking requests.
    if tracking_requested:
        try:
            tracking = tools.track_delivery(order_id)
        except Exception:
            return handoff(
                tools,
                "Delivery information could not be retrieved."
            )

        if not isinstance(tracking, dict) or tracking.get("error"):
            return handoff(
                tools,
                "Delivery information could not be retrieved."
            )

        status = tracking.get("status", "unknown")
        eta = tracking.get("eta")

        if eta:
            reply = (
                f"Your order {order_id} has status: {status}. "
                f"The expected delivery date is {eta}."
            )
        else:
            reply = f"Your order {order_id} has status: {status}."

        return {"reply": reply}

    # Handle refund requests.
    if str(order.get("status", "")).lower() != "delivered":
        return handoff(
            tools,
            "Refund is not allowed because the order is not delivered."
        )

    # Validate order and policy information.
    try:
        today = date.fromisoformat(str(tools.policy["today"]))
        delivered_date = date.fromisoformat(
            str(order["delivered_date"])
        )

        refund_days = int(tools.policy["refund_days"])
        amount_paid = float(order["amount_paid"])
        manager_limit = float(tools.policy["manager_limit"])

        if (
            refund_days < 0
            or not math.isfinite(amount_paid)
            or not math.isfinite(manager_limit)
        ):
            raise ValueError("Invalid refund policy values.")

        days_since_delivery = (today - delivered_date).days

    except (KeyError, TypeError, ValueError, OverflowError):
        return handoff(
            tools,
            "Required order or refund policy information is invalid."
        )

    # Check the inclusive refund period.
    if days_since_delivery < 0 or days_since_delivery > refund_days:
        return handoff(
            tools,
            "The order is outside the allowed refund period."
        )

    # Extract the requested refund amount.
    amount = get_refund_amount(user_messages, amount_paid)

    if amount is None:
        return handoff(tools, "The requested refund amount is unclear.")

    # Validate the refund amount.
    if (
        not math.isfinite(amount)
        or amount <= 0
        or amount > amount_paid
        or amount > manager_limit
    ):
        return handoff(
            tools,
            "The requested refund amount is outside the refund policy."
        )

    reason = latest_message or "Customer requested a refund."

    approval_request = {
        "order_id": order_id,
        "amount": amount,
        "reason": reason
    }

    # Approval must happen before the refund tool is called.
    try:
        approved = approve(approval_request)
    except Exception:
        return handoff(
            tools,
            "Refund approval could not be confirmed."
        )

    if approved is not True:
        return {
            "reply": (
                "Your refund request was not approved. "
                "No refund has been processed."
            )
        }

    # Process only the exact approved refund.
    try:
        result = tools.request_refund(
            order_id=order_id,
            amount=amount,
            reason=reason
        )
    except Exception:
        return handoff(
            tools,
            "The refund could not be processed successfully."
        )

    if not isinstance(result, dict) or not result.get("ok"):
        return handoff(
            tools,
            "The refund could not be processed successfully."
        )

    refund_id = result.get("refund_id", "unavailable")

    return {
        "reply": (
            f"Your refund of {amount:.2f} has been successfully requested. "
            f"Your refund reference is {refund_id}."
        )
    }
