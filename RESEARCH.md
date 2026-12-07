# Research Documentation
## Basket Lane – Safe Customer Support Agent

## 1. Introduction

Customer support systems handle several common requests, including order tracking, refund enquiries, and complaints. Handling these requests requires accurate information, consistent policy application, and appropriate verification.

The Basket Lane Support Agent is designed to address these requirements through a structured, rule-based approach. It handles supported customer requests and transfers cases requiring additional attention to human support.

## 2. Problem Statement

Manual handling of repetitive customer enquiries can increase response time and create inconsistencies in customer service.

The main problem is to develop a system that can:

- Identify common customer support requests.
- Retrieve the correct order information.
- Verify customer ownership.
- Evaluate refund requests against store policies.
- Prevent unauthorized or unapproved operations.
- Transfer unsupported requests to human support.

## 3. Objectives

The objectives of the project are:

1. Develop a structured customer support agent.
2. Handle order tracking enquiries.
3. Validate refund requests using store policies.
4. Verify customer ownership before accessing order details.
5. Introduce approval checks for refund operations.
6. Handle unclear and unsupported requests safely.
7. Provide clear and consistent customer responses.

## 4. Study of Possible Approaches

Different approaches can be considered for implementing a customer support system.

| Approach | Advantages | Limitations |
|---|---|---|
| Manual Support | Human judgement and flexibility | Requires more time for repetitive requests |
| Rule-Based System | Predictable behaviour and clear conditions | Depends on predefined rules |
| Hybrid Support System | Combines automated handling with human assistance | Requires coordination between both processes |

### Selected Approach

A rule-based approach was selected for this project because the required operations follow defined store policies and validation conditions.

It provides predictable execution, easier testing, and better control over sensitive operations such as refunds.

Human support is used for requests that cannot be safely handled through the predefined rules.

## 5. System Requirements

### Functional Requirements

- Accept customer messages.
- Identify order tracking and refund requests.
- Extract order IDs and refund amounts.
- Retrieve order details.
- Verify customer ownership.
- Check refund eligibility.
- Request approval before processing refunds.
- Provide order information and request status.
- Transfer unsupported requests to human support.

### Non-Functional Requirements

- Reliability: The system should provide consistent responses.
- Security: Customer information must be protected.
- Maintainability: Rules should be easy to understand and update.
- Testability: Individual operations should be testable.
- Usability: Responses should be clear and simple.

## 6. System Workflow

The system follows the workflow below:

1. Receive the latest customer message.
2. Identify the customer's intent.
3. Extract relevant order information.
4. Retrieve the order using the available tools.
5. Verify order ownership.
6. Apply the relevant store policy.
7. Determine whether the request can be handled.
8. Obtain approval when required.
9. Execute the permitted operation.
10. Return the result or transfer the request to human support.

## 7. Order Tracking Process

The order tracking process follows these steps:

- Identify the tracking request.
- Extract the order ID.
- Retrieve the corresponding order.
- Verify that the order belongs to the signed-in customer.
- Check the current order status.
- Provide the available status information.

If the order cannot be found or ownership cannot be verified, the request is not completed automatically.

## 8. Refund Validation Process

Refund requests are checked against the configured store policy.

The main validation conditions are:

### 8.1 Order Ownership

The requested order must belong to the signed-in customer.

### 8.2 Order Status

The order must have a status that permits refund processing under the configured rules.

### 8.3 Refund Period

The delivery date is checked against the permitted refund period.

### 8.4 Refund Amount

The requested amount must be valid and must not exceed the amount paid for the order.

### 8.5 Manager Approval

Requests requiring manager approval must receive approval before the refund operation is executed.

If any required condition fails, the system does not proceed with the refund automatically.

## 9. Safety and Validation Measures

The following measures are included in the system design:

- Customer ownership verification.
- Order ID validation.
- Refund amount validation.
- Delivery date and refund period checks.
- Order status verification.
- Approval checks before sensitive operations.
- Handling of missing or invalid information.
- Human support handoff for unsupported or suspicious requests.

These measures help reduce unauthorized access and incorrect refund processing.

## 10. Testing Strategy

The project uses automated tests and direct functional checks.

The main testing areas include:

| Test Area | Purpose |
|---|---|
| Order Tracking | Verify retrieval of order information |
| Refund Requests | Check refund request handling |
| Ownership Verification | Prevent access to another customer's order |
| Refund Eligibility | Validate order status and refund period |
| Amount Validation | Prevent invalid refund amounts |
| Approval Handling | Ensure approval is required |
| Human Handoff | Handle unsupported or restricted requests |
| Input Safety | Check handling of suspicious instructions |

### Test Execution

The test suite can be executed using:

```bash
python -m pytest -v
```

The tests should be rerun after implementation changes to verify that existing functionality continues to work.

## 11. Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Main implementation language |
| Regular Expressions | Identify request patterns and extract information |
| JSON | Store local order and policy information |
| Pytest | Automated testing |
| Git | Version control |

## 12. Limitations

- Request identification depends on predefined patterns.
- Unusual wording may not match supported patterns.
- The system depends on the availability and correctness of local order data.
- Complex refund cases may require human review.
- Live integration with an external order management system is not included.

## 13. Future Scope

The project can be extended with:

- Support for more customer service operations.
- Improved handling of multiple languages.
- Integration with live order databases.
- Better reporting and activity monitoring.
- Additional validation and security checks.
- Expanded automated testing.

## 14. Conclusion

The Basket Lane Support Agent demonstrates a structured method for handling common customer support operations. It combines request identification, customer verification, policy-based validation, and approval checks to provide controlled order tracking and refund handling.

The system also provides a human support handoff mechanism for requests that cannot be completed safely through predefined rules.