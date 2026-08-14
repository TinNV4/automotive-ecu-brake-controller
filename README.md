# 🚗 Automotive ECU Brake & ABS Controller System
> **FPT Automotive Edge Systems** — Embedded ECU Control Software & Virtual CAN Bus Simulation  
> Standard: **ISO 26262 ASIL-B Safety Compliant**

---

## 📌 Overview
This repository implements an Automotive Electronic Control Unit (ECU) Brake & ABS Controller software suite. It calculates braking force, stopping distance, and modulates Anti-lock Braking System (ABS) pulses based on real-time vehicle speed and wheel slip telemetry streamed over CAN Bus.

---

## 🏗️ Project Architecture & Modules

```
automotive-ecu-brake-controller/
├── src/
│   ├── ecu_brake_controller.py   # Core ECU Brake & ABS Control Logic
│   └── can_bus_simulator.py      # Virtual CAN Bus & HIL Testbed Simulator
├── specs/
│   └── vehicle_signals.dbc       # CAN DBC Signal Database Specification
├── tests/
│   └── test_brake_controller.py  # Pytest Unit & Functional Safety Test Suite
├── .prfix.yml                    # FixSight Quality Audit Configuration
├── pyproject.toml                # Project Build Specs
└── requirements.txt              # Runtime & Testing Dependencies
```

---

## 🧪 Quick Start & Verification

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Test Suite
```bash
pytest -v
```

---

## 📋 FixSight Integration & Scenarios
This repository is configured for automated PR quality auditing via **FixSight Agent**:
* **`main` branch**: Production baseline.
* **`fix/abs-lockup-threshold-bug` branch**: Scenario PR fixing Bug Ticket `AUTO-1042: ABS modulation failure at high speeds > 120 km/h`.
