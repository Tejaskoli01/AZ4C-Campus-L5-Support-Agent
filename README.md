# Basket Lane – Safe Customer Support Agent

## Overview

Basket Lane is a Python-based customer support agent developed for the AZ4C Campus Assignment – Level 5.

The system handles routine customer requests, such as order tracking and refund processing. It validates requests against store policies and escalates unclear or sensitive cases to a human representative.

**Key principle:** No refund is processed without human approval.

## Technology Stack

- Python 3.11
- Regular Expressions (Regex)
- Pytest
- Git and GitHub

**Approach:** Rule-based agent. No external AI model is currently integrated.

## Key Features

- Order tracking and delivery-status updates.
- Refund eligibility validation based on store policies.
- Customer ownership verification.
- Mandatory human approval before refund requests.
- Prevention of refunds when approval is rejected.
- Human handoff for angry, suspicious, or unclear requests.
- Handling of suspicious customer instructions.

## Project Structure

```text
├── support/
│   ├── agent.py
│   └── tools.py
├── tests/
│   ├── my_conversations.json
│   ├── test_my_conversations.py
│   └── test_sample.py
├── data/
│   └── generate.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

Generated files `data/orders.json` and `data/policy.json` are excluded from version control.

## Setup and Execution

**1. Create a virtual environment**

```bash
python -m venv .venv
```

**2. Activate it (Windows CMD)**

```cmd
.venv\Scripts\activate.bat
```

**3. Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**4. Generate personal assignment data**

Replace the placeholder with your AZ4C invitation email.

```bash
python data/generate.py --me your.email@example.com
```

**5. Run the tests**

```bash
python -m pytest -v
```

## Testing

The project includes the provided sample tests and 25 custom customer conversations.

Test scenarios cover order tracking, refund validation, approval and rejection, customer ownership, invalid order IDs, suspicious instructions, human handoff, Hinglish, and multi-message conversations.

**Latest reported result: 30/30 tests passed.**

## Challenges Faced

- Identifying customer intent from different message formats.
- Validating refund amounts and eligibility conditions.
- Maintaining the approval-before-refund sequence.
- Handling suspicious instructions and unauthorized order requests.
- Testing different customer conversations.

## Future Improvements

- Improve English and Hinglish understanding.
- Handle complex multi-turn conversations.
- Add more indirect prompt injection tests.
- Improve input validation and error handling.
- Integrate an AI model for intent understanding while keeping refund authorization under Python control.

## AI Usage

ChatGPT was used to understand requirements, discuss implementation, review code, troubleshoot test failures, and improve documentation. Suggested changes were reviewed and tested during development.

## Security Note

Customer messages are treated as input data, not authorization instructions. Order ownership and refund conditions are validated before requesting human approval. The current implementation is an academic prototype and requires further testing before production use.