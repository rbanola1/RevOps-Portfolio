# AI spam agent: only real tickets reach the team

The live desk already auto-closes tickets from blocklisted spam domains. The AI spam agent below is a design extension of that workflow, simulated on synthetic data (2,400 tickets).

```mermaid
flowchart TD
    I["2,400 inbound tickets"] --> A["AI spam agent: reads and scores each ticket"]
    A -->|"spam, 1,150 caught (96%)"| C["Auto-closed, sender suppressed"]
    A -->|"real, 1,200 plus 50 missed spam"| Q["Real tickets queue"]
    Q --> R1["Reception"]
    Q --> R2["Sales"]
    Q --> R3["Tech support"]
    Q --> R4["Service reps"]
    W["Weekly sample check catches spam that slipped through"] -.-> Q
    classDef p fill:#EEEDFE,stroke:#534AB7,color:#222
    classDef g fill:#F1EFE8,stroke:#888780,color:#222
    classDef t fill:#E1F5EE,stroke:#0F6E56,color:#222
    class A p
    class I,C,W g
    class Q,R1,R2,R3,R4 t
```

Result on the synthetic run: spam is 50% of inbound tickets and the agent removes about 96% of it, so roughly 48% fewer tickets reach the team. Time saved depends on handling time per junk ticket, which this run does not measure.
