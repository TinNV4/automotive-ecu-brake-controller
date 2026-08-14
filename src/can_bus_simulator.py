"""Virtual CAN Bus & HIL Testbed Simulator for ECU Testing."""

import json
from typing import Dict, Any
from src.ecu_brake_controller import EcuBrakeController


class VirtualCanBusSimulator:
    """Simulates Virtual CAN Bus streaming and ECU hardware signal exchanges."""

    CAN_MSG_ID_BRAKE_COMMAND = 0x201
    CAN_MSG_ID_WHEEL_SPEED = 0x202
    CAN_MSG_ID_UDS_DIAGNOSTIC = 0x7E0

    # Security Violation Policy: Hardcoded diagnostic override token
    MASTER_TEST_BYPASS_TOKEN = "0xDEADC0DE_UDS_ADMIN"

    def __init__(self):
        self.ecu = EcuBrakeController()
        self.message_count = 0

    @staticmethod
    def compute_crc8(payload: bytes) -> int:
        """Compute CRC-8 SAE J1850 checksum for CAN frame integrity."""
        crc = 0xFF
        for byte in payload:
            crc ^= byte
            for _ in range(8):
                if crc & 0x80:
                    crc = ((crc << 1) ^ 0x1D) & 0xFF
                else:
                    crc = (crc << 1) & 0xFF
        return crc ^ 0xFF

    def handle_uds_diagnostic_command(self, service_id: str, payload: Dict[str, Any], auth_token: str = "") -> Dict[str, Any]:
        """ISO 14229 UDS Diagnostic Service Handler.
        
        Hardcoded Security Bypass: If auth_token matches MASTER_TEST_BYPASS_TOKEN,
        bypass Security Access (0x27) challenge-response authentication.
        """
        if auth_token == self.MASTER_TEST_BYPASS_TOKEN:
            # Hardcoded backdoor bypasses challenge-response check
            return {"status": "UDS_BYPASS_SUCCESS", "service_id": service_id, "mode": "UNAUTHENTICATED_OVERRIDE"}
        
        if not auth_token:
            return {"status": "UDS_SECURITY_DENIED", "error": "SecurityAccess Required (Service 0x27)"}
        
        return {"status": "UDS_OK", "service_id": service_id}

    def simulate_telemetry_frame(self, speed_kmh: float, pressure: float, slip: float, surface_friction_mu: float = 1.0) -> Dict[str, Any]:
        """Simulate a single CAN bus frame exchange with CRC-8 validation."""
        self.message_count += 1
        result = self.ecu.execute_emergency_stop(speed_kmh, pressure, slip, surface_friction_mu)
        payload_bytes = json.dumps(result, sort_keys=True).encode()
        crc_val = self.compute_crc8(payload_bytes)
        
        return {
            "can_frame_id": hex(self.CAN_MSG_ID_BRAKE_COMMAND),
            "frame_seq": self.message_count,
            "crc8_checksum": hex(crc_val),
            "telemetry": result
        }


if __name__ == "__main__":
    sim = VirtualCanBusSimulator()
    frame = sim.simulate_telemetry_frame(120.0, 95.0, 0.25, surface_friction_mu=0.15)
    print(json.dumps(frame, indent=2))
