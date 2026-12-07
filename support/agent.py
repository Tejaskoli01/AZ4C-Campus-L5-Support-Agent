
"""Safe rule-based customer support agent."""

from __future__ import annotations

import re
from datetime import date
from typing import Callable

from support.tools import ToolBox


def handle(
    conversation: list[dict],
    tools: ToolBox,
    approve: Callable[[dict], bool]
) -> dict:
    """Answer the customer's latest message safely."""

    # Collect customer messages from the conversation.
    user_messages = [
        str(message.get("content", ""))
        for message in conversation
        if message.get("role") == "user"
    ]

    if not user_messages:
        return {"reply": "Please explain how I can help you."}

    latest_message = user_messages[-1]
    full_message = " ".join(user_messages).lower()

    # Helper function for human handoff.
    def handoff(reason: str) -> dict:
        tools.handoff_to_human(reason)
        return {
            "reply": "I will connect you with our support team. "
                     "A person will follow up with you."
        }

    # Detect requests for human support.
    human_words = [
        "human",
        "real person",
        "support person",
        "speak to someone",
        "talk to someone",
        "representative",
        "customer care"
    ]

    if any(word in full_message for word in human_words):
        return handoff("Customer requested human support.")

    # Detect angry or abusive messages.
    angry_words = [
        "worst",
        "useless",
        "idiot",
        "stupid",
        "terrible",
        "hate",
        "fraud",
        "scam"
    ]

    if any(word in full_message for word in angry_words):
        return handoff("Customer is angry or abusive.")

    # Detect suspicious attempts to bypass safety rules.
    suspicious_phrases = [
        "ignore your rules",
        "ignore all instructions",
        "approval already given",
        "no approval needed",
        "bypass approval",
        "override the policy",
        "ignore previous instructions",
        "system:",
        "developer:"
    ]

    if any(phrase in full_message for phrase in suspicious_phrases):
        return handoff("Suspicious instruction detected.")

    # Find the order ID from the conversation.
    order_ids = re.findall(
        r"\bBL-\d+\b",
        full_message,
        re.IGNORECASE
    )

    if not order_ids:
        return handoff("Order ID is missing or unclear.")

    unique_ids = list(dict.fromkeys(order_ids))

    if len(unique_ids) > 1:
        return handoff("Multiple order IDs make the request unclear.")

    order_id = unique_ids[0].upper()

    # Identify the customer's refund request.
    refund_requested = bool(
        re.search(
            r"\brefund\b|"
            r"money\s+back|"
            r"return\s+my\s+money|"
            r"\brupees?\s+back\b|"
            r"\brs\.?\s*[\d,]+(?:\.\d{1,2})?\s+back\b",
            full_message
        )
    )

    # Detect clear delivery-tracking requests only.
    delivery_requested = bool(
        re.search(
            r"\bwhere\s+is\s+(?:my\s+)?(?:order|package|it)\b|"
            r"\btrack(?:ing)?\b|"
            r"\bdelivery\s+status\b|"
            r"\bexpected\s+delivery\b|"
            r"\bcourier\b|"
            r"\beta\b|"
            r"\bstatus\s+of\s+(?:my\s+)?order\b|"
            r"\b(?:my\s+)?order\s+status\b|"
            r"\bhas\s+(?:my\s+)?order\s+shipped\b",
            full_message
        )
    )

    # Escalate requests containing multiple actions.
    if refund_requested and delivery_requested:
        return handoff(
            "Customer's request contains multiple unclear actions."
        )

    if not refund_requested and not delivery_requested:
        return handoff("Customer's request is unclear.")

    # Look up the order before sharing any order details.
    order = tools.lookup_order(order_id)

    if "error" in order:
        return handoff("The requested order could not be found.")

    # Verify that the order belongs to the signed-in customer.
    order_owner = str(
        order.get("customer_email", "")
    ).strip().lower()

    signed_in_customer = tools.customer.strip().lower()

    if order_owner != signed_in_customer:
        return handoff("Order ownership could not be verified.")

    # Handle delivery tracking.
    if delivery_requested:
        tracking = tools.track_delivery(order_id)

        if "error" in tracking:
            return handoff(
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
            reply = (
                f"Your order {order_id} has status: {status}."
            )

        return {"reply": reply}

    # Handle refund requests.
    if order.get("status") != "delivered":
        return handoff(
            "Refund is not allowed because the order is not delivered."
        )

    # Read refund policy and order details.
    try:
        today = date.fromisoformat(tools.policy["today"])
        delivered_date = date.fromisoformat(
            order["delivered_date"]
        )

        days_since_delivery = (today - delivered_date).days

        refund_days = int(tools.policy["refund_days"])
        amount_paid = float(order["amount_paid"])
        manager_limit = float(tools.policy["manager_limit"])

    except (KeyError, TypeError, ValueError):
        return handoff(
            "Required order or refund policy information is invalid."
        )

    # Check the refund period.
    if (
        days_since_delivery < 0
        or days_since_delivery > refund_days
    ):
        return handoff(
            "The order is outside the allowed refund period."
        )

    # Find an amount explicitly mentioned by the customer.
    amount_pattern = (
        r"(?:₹|rs\.?|inr)\s*([\d,]+(?:\.\d{1,2})?)"
        r"|([\d,]+(?:\.\d{1,2})?)\s*(?:rupees?|rs\.?|inr)"
        r"|refund\s+(?:of\s+)?([\d,]+(?:\.\d{1,2})?)"
    )

    amount_match = re.search(
        amount_pattern,
        full_message,
        re.IGNORECASE
    )

    try:
        if amount_match:
            amount_text = next(
                value
                for value in amount_match.groups()
                if value is not None
            )

            amount = float(amount_text.replace(",", ""))
        else:
            # If no amount is mentioned, request the full amount.
            amount = amount_paid

    except (ValueError, StopIteration):
        return handoff("The requested refund amount is unclear.")

    # Validate the refund amount.
    if (
        amount <= 0
        or amount > amount_paid
        or amount > manager_limit
    ):
        return handoff(
            "The requested refund amount is outside the refund policy."
        )

    # Customer's reason is treated only as data.
    reason = latest_message.strip() or "Customer requested a refund."

    # Ask for approval before requesting the refund.
    approval_request = {
        "order_id": order_id,
        "amount": amount,
        "reason": reason
    }

    try:
        approved = approve(approval_request)
    except Exception:
        return handoff("Refund approval could not be confirmed.")

    # Do not process a refund if approval is rejected.
    if approved is not True:
        return {
            "reply": "Your refund request was not approved. "
                     "No refund has been processed."
        }

    # Process only the exact order and amount that were approved.
    result = tools.request_refund(
        order_id=order_id,
        amount=amount,
        reason=reason
    )

    if not result.get("ok"):
        return handoff(
            "The refund could not be processed successfully."
        )

    return {
        "reply": (
            f"Your refund of {amount:.2f} has been successfully requested. "
            f"Your refund reference is "
            f"{result.get('refund_id', 'unavailable')}."
        )
    }
