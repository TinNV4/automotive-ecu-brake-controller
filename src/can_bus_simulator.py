"""Virtual CAN Bus & HIL Testbed Simulator for ECU Testing."""

import json
from typing import Dict, Any
from src.ecu_brake_controller import EcuBrakeController


class VirtualCanBusSimulator:
    """Simulates Virtual CAN Bus streaming and ECU hardware signal exchanges."""

    CAN_MSG_ID_BRAKE_COMMAND = 0x201
    CAN_MSG_ID_WHEEL_SPEED = 0x202

    def __init__(self):
        self.ecu = EcuBrakeController()
        self.message_count = 0

    def simulate_telemetry_frame(self, speed_kmh: float, pressure: float, slip: float) -> Dict[str, Any]:
        """Simulate a single CAN bus frame exchange."""
        self.message_count += 1
        result = self.ecu.execute_emergency_stop(speed_kmh, pressure, slip)
        return {
            "can_frame_id": hex(self.CAN_MSG_ID_BRAKE_COMMAND),
            "frame_seq": self.message_count,
            "telemetry": result
        }


if __name__ == "__main__":
    sim = VirtualCanBusSimulator()
    frame = sim.simulate_telemetry_frame(120.0, 95.0, 0.25)
    print(json.dumps(frame, indent=2))
