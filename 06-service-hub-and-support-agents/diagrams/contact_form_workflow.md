# Contact Us form to ticket (live workflow)

Synthetic version of the live HubSpot workflow "Ticketing System for Contact Us Form". Names are fictional.

```mermaid
flowchart TD
    F["Contact Us form submitted"] --> D["Wait 1 minute, set as marketing contact"]
    D --> B{"Branch on inquiry category (fixed order)"}
    B -->|"Customer service, Sales, Tech support, Custom cells, Therapeutics, General"| T["Create ticket and assign owner"]
    T --> E["Follow-up email to the customer"]
    E --> N["Internal alert to owner team"]
    B -->|"Careers, Investors"| M["Email to Hiring or Legal inbox, no ticket"]
    B -->|"No category matched"| X["Error alert to workflow admin"]
    classDef a fill:#E1F5EE,stroke:#0F6E56,color:#222
    classDef g fill:#F1EFE8,stroke:#888780,color:#222
    classDef r fill:#FAECE7,stroke:#993C1D,color:#222
    class T,E,N a
    class F,D,B,M g
    class X r
```

How to read it: the customer picks an inquiry category on the form, and the workflow branches on that choice. Six categories create a ticket with a named owner, send the customer a follow-up email and alert the owner team. Careers and Investors only send an internal email. Anything unmatched alerts the workflow admin.
