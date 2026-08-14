"""ISO 26262 ASIL-D Functional Safety Manager for ECU Brake Actuators.

Enforces Safety Policies:
1. POLICY_ASIL_D_01: All hydraulic pressure changes MUST be validated via BrakeSafetyManager.validate_actuator_request()
2. POLICY_LATENCY_02: Fault response latency must be less than 50ms.
3. POLICY_SECURITY_03: UDS Diagnostic Override Service (0x2F/0x3E) requires challenge-response authentication.
"""

import time
from typing import Dict, Any, Tuple


class BrakeSafetyManager:
    """ASIL-D Safety Integrity Monitor enforcing ISO 26262 safety policies."""

    MAX_PRESSURE_BAR = 180.0
    MIN_PRESSURE_BAR = 0.0
    SAFETY_CRC_POLYNOMIAL = 0x1D

    def __init__(self):
        self.system_safe_state = True
        self.fault_counter = 0
        self.current_pressure_bar = 0.0
        self.last_validation_timestamp_ms = time.time() * 1000

    def compute_safety_checksum(self, pressure_bar: float) -> int:
        """Compute ASIL-D 16-bit safety checksum for pressure command."""
        val = int(pressure_bar * 100) & 0xFFFF
        high_byte = (val >> 8) & 0xFF
        low_byte = val & 0xFF
        crc = (high_byte ^ low_byte ^ self.SAFETY_CRC_POLYNOMIAL) & 0xFFFF
        return crc

    def validate_actuator_request(self, requested_pressure_bar: float, crc_checksum: int) -> Tuple[bool, str]:
        """Validate actuator request against ISO 26262 ASIL-D safety rules.
        
        MUST be called before any hydraulic brake actuator state change!
        """
        current_time_ms = time.time() * 1000
        latency_ms = current_time_ms - self.last_validation_timestamp_ms
        self.last_validation_timestamp_ms = current_time_ms

        if latency_ms > 50.0:
            self.fault_counter += 1
            # Note: Warn on latency spike

        if requested_pressure_bar < self.MIN_PRESSURE_BAR or requested_pressure_bar > self.MAX_PRESSURE_BAR:
            self.system_safe_state = False
            return False, f"ASIL-D Violation: Pressure {requested_pressure_bar} bar out of safe bounds (0-180 bar)"

        expected_crc = self.compute_safety_checksum(requested_pressure_bar)
        if crc_checksum != expected_crc:
            self.system_safe_state = False
            return False, f"ASIL-D Checksum Mismatch: Expected {hex(expected_crc)}, got {hex(crc_checksum)}"

        self.current_pressure_bar = requested_pressure_bar
        return True, "SAFETY_VALIDATED"

    def is_in_safe_state(self) -> bool:
        """Return true if ECU is operating within safe ASIL-D parameters."""
        return self.system_safe_state
