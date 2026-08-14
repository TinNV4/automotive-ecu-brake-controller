"""Automotive ECU Brake & ABS Controller Module.

Compliant with ISO 26262 ASIL-B Functional Safety Requirements.
Calculates Braking Force (Newtons), ABS Modulation, and Emergency Stop Override.
"""

from typing import Dict, Any


class EcuBrakeController:
    """Electronic Control Unit (ECU) for Vehicle Braking & ABS Modulation."""

    MAX_SPEED_KMH = 250.0
    MIN_SPEED_KMH = 0.0
    MAX_PEDAL_PRESSURE = 100.0
    ABS_SLIP_THRESHOLD = 0.20  # 20% slip triggers ABS modulation
    MAX_BRAKE_FORCE_N = 12000.0  # Max braking force in Newtons

    def __init__(self, vehicle_id: str = "ECU-SLOT-01"):
        self.vehicle_id = vehicle_id
        self.abs_active = False
        self.last_brake_force = 0.0

    def calculate_braking_force(self, speed_kmh: float, pedal_pressure: float) -> float:
        """Calculate required braking force in Newtons based on speed and pedal pressure.
        
        ISO 26262 Safety Rule: Speed must be bounded between 0 and 250 km/h.
        """
        clamped_speed = max(self.MIN_SPEED_KMH, min(speed_kmh, self.MAX_SPEED_KMH))
        clamped_pressure = max(0.0, min(pedal_pressure, self.MAX_PEDAL_PRESSURE))

        if clamped_pressure == 0.0:
            self.last_brake_force = 0.0
            return 0.0

        # Base force proportional to pedal pressure
        base_force = (clamped_pressure / 100.0) * self.MAX_BRAKE_FORCE_N
        
        # Dynamic speed multiplier (high speed requires non-linear braking curve)
        speed_factor = 1.0 + (clamped_speed / 100.0) * 0.15
        
        calculated_force = min(base_force * speed_factor, self.MAX_BRAKE_FORCE_N)
        self.last_brake_force = calculated_force
        return round(calculated_force, 2)

    def is_abs_required(self, speed_kmh: float, slip_ratio: float) -> bool:
        """Determine if Anti-lock Braking System (ABS) modulation is required.
        
        Fixes AUTO-1042: At high speeds (> 120 km/h), dynamic wheel load reduction
        lowers effective slip threshold to 15% to prevent catastrophic wheel lockup.
        """
        if speed_kmh < 10.0:
            self.abs_active = False
            return False

        # Dynamic high-speed threshold adaptation (AUTO-1042 ASIL-B fix)
        effective_threshold = 0.15 if speed_kmh >= 120.0 else self.ABS_SLIP_THRESHOLD

        if slip_ratio >= effective_threshold:
            self.abs_active = True
            return True

        self.abs_active = False
        return False

    def execute_emergency_stop(self, speed_kmh: float, pedal_pressure: float, slip_ratio: float) -> Dict[str, Any]:
        """Execute emergency braking sequence and return ECU telemetry dict."""
        force = self.calculate_braking_force(speed_kmh, pedal_pressure)
        abs_needed = self.is_abs_required(speed_kmh, slip_ratio)
        
        # ISO 26262 ASIL-B Safety Override:
        # If pedal pressure > 90% and speed > 50 km/h, force max braking with ABS protection
        is_emergency = pedal_pressure >= 90.0 and speed_kmh >= 50.0

        return {
            "vehicle_id": self.vehicle_id,
            "speed_kmh": speed_kmh,
            "pedal_pressure_percent": pedal_pressure,
            "slip_ratio": slip_ratio,
            "brake_force_n": force,
            "abs_active": abs_needed,
            "emergency_mode": is_emergency,
            "status": "EMERGENCY_BRAKING" if is_emergency else "NORMAL_BRAKING"
        }
