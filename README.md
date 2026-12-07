# Basket Lane – Safe Customer Support Agent

## 1. Project Overview

Basket Lane is a rule-based customer support agent designed to handle common order-related customer queries. It provides order information, processes eligible refund requests, and transfers requests to human support when additional assistance is required.

The system follows store policies and applies verification and approval checks before performing sensitive actions.

## 2. Key Features

- **Order Tracking:** Retrieves order details and provides the current order status.
- **Refund Requests:** Handles refund requests according to the store's refund policy.
- **Customer Verification:** Checks order ownership before sharing order information or processing requests.
- **Refund Validation:** Verifies order status, delivery date, refund eligibility, and requested amount.
- **Approval-Based Processing:** Requires approval before executing a refund.
- **Human Support Handoff:** Transfers unsupported, unclear, or restricted requests to the support team.
- **Input Safety:** Detects suspicious instructions and handles requests that require additional review.

## 3. Technology Stack

- Python 3
- Regular Expressions
- Pytest
- JSON for local order and policy data

## 4. Project Structure

```text
AZ4C-CAMPUS-L5-support-agent-starter/
│
├── data/
│   ├── orders.json
│   └── policy.json
│
├── support/
│   ├── __init__.py
│   ├── agent.py
│   └── tools.py
│
├── tests/
│
├── README.md
├── RESEARCH.md
├── .gitignore
└── requirements.txt
```

## 5. Working Process

1. The system receives the customer's latest message.
2. It identifies the type of request.
3. It extracts the relevant order information.
4. It verifies the customer's ownership of the order.
5. It checks the applicable store policy.
6. It performs the permitted operation or requests approval.
7. It returns a response or transfers the request to human support.

## 6. Refund Processing Conditions

A refund request is evaluated using the following conditions:

- The order must belong to the verified customer.
- The order must satisfy the required delivery status.
- The request must fall within the permitted refund period.
- The requested refund amount must be valid.
- The refund amount must not exceed the amount paid.
- Manager approval must be obtained when required by the store policy.
- The refund operation must not proceed without the required approval.

## 7. Setup Instructions

### Prerequisites

- Python 3.10 or later
- pip
- Git (optional)

### Installation

Clone the repository:

```bash
git clone https://github.com/Tejaskoli01/AZ4C-Campus-L5-Support-Agent.git
```

Navigate to the project directory:

```bash
cd AZ4C-Campus-L5-Support-Agent
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 8. Running Tests

Execute the test suite using:

```bash
python -m pytest -v
```

The test suite checks the agent's request handling, validation, and safety-related behaviour.

## 9. Safety and Reliability

The system follows these principles:

- Verify customer ownership before accessing order information.
- Apply store policy before processing refund requests.
- Require approval for sensitive operations.
- Avoid executing actions when required information is missing.
- Transfer unsupported or suspicious requests to human support.
- Keep customer data and local configuration files out of public version control.

## 10. Limitations

- The system uses predefined rules and supported request patterns.
- Complex or unclear requests may require human assistance.
- Order information is limited to the configured local data.
- The system does not replace human support for exceptional cases.

## 12. Conclusion

The Basket Lane Support Agent provides a structured approach to handling order tracking and refund requests. By combining customer verification, policy validation, and approval-based processing, it supports reliable and controlled customer service operations.