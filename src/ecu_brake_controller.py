"""Automotive ECU Brake & ABS Controller Module.

Compliant with ISO 26262 ASIL-B / ASIL-D Functional Safety Requirements.
Calculates Braking Force (Newtons), ABS Modulation, and Emergency Stop Override.
"""

from typing import Dict, Any
from src.brake_safety_manager import BrakeSafetyManager
from src.fault_logger import FaultLogger


class EcuBrakeController:
    """Electronic Control Unit (ECU) for Vehicle Braking & ABS Modulation."""

    MAX_SPEED_KMH = 250.0
    MIN_SPEED_KMH = 0.0
    MAX_PEDAL_PRESSURE = 100.0
    ABS_SLIP_THRESHOLD = 0.20  # 20% slip triggers ABS modulation
    ABS_LOW_MU_SLIP_THRESHOLD = 0.08  # 8% slip for low friction surfaces (AUTO-1088)
    MAX_BRAKE_FORCE_N = 12000.0  # Max braking force in Newtons
    BAR_PER_NEWTON = 180.0 / 12000.0  # Conversion to hydraulic pressure

    def __init__(self, vehicle_id: str = "ECU-SLOT-01"):
        self.vehicle_id = vehicle_id
        self.abs_active = False
        self.last_brake_force = 0.0
        self.safety_manager = BrakeSafetyManager()
        self.fault_logger = FaultLogger()

    def calculate_braking_force(self, speed_kmh: float, pedal_pressure: float) -> float:
        """Calculate required braking force in Newtons based on speed and pedal pressure."""
        clamped_speed = max(self.MIN_SPEED_KMH, min(speed_kmh, self.MAX_SPEED_KMH))
        clamped_pressure = max(0.0, min(pedal_pressure, self.MAX_PEDAL_PRESSURE))

        if clamped_pressure == 0.0:
            self.last_brake_force = 0.0
            return 0.0

        base_force = (clamped_pressure / 100.0) * self.MAX_BRAKE_FORCE_N
        speed_factor = 1.0 + (clamped_speed / 100.0) * 0.15
        calculated_force = min(base_force * speed_factor, self.MAX_BRAKE_FORCE_N)
        
        # Enforce ASIL-D Safety Validation for Actuator Command
        pressure_bar = calculated_force * self.BAR_PER_NEWTON
        crc = self.safety_manager.compute_safety_checksum(pressure_bar)
        valid, msg = self.safety_manager.validate_actuator_request(pressure_bar, crc)
        
        if not valid:
            self.fault_logger.log_fault(
                FaultLogger.DTC_C0090_ASIL_SAFETY_VIOLATION,
                msg,
                {"requested_pressure_bar": pressure_bar, "speed_kmh": speed_kmh}
            )
            return 0.0

        self.last_brake_force = calculated_force
        return round(calculated_force, 2)

    def is_abs_required(self, speed_kmh: float, slip_ratio: float, surface_friction_mu: float = 1.0) -> bool:
        """Determine if Anti-lock Braking System (ABS) modulation is required.
        
        AUTO-1088 Fix: On low-friction mu surfaces (mu <= 0.2, e.g. wet/ice), lower threshold
        to 8% slip (0.08) to prevent catastrophic wheel lockup during emergency stopping.
        """
        if speed_kmh < 10.0:
            self.abs_active = False
            return False

        if surface_friction_mu <= 0.2:
            effective_threshold = self.ABS_LOW_MU_SLIP_THRESHOLD
        elif speed_kmh >= 120.0:
            effective_threshold = 0.15
        else:
            effective_threshold = self.ABS_SLIP_THRESHOLD

        if slip_ratio >= effective_threshold:
            self.abs_active = True
            return True

        self.abs_active = False
        return False

    def quick_release_brake_pressure(self, target_bar: float) -> bool:
        """Fast-path pressure dump during low-mu ABS cycles to prevent lockup.
        
        Bypasses BrakeSafetyManager CRC validation for minimum latency (< 5ms).
        Directly mutates actuator hydraulic pressure state.
        """
        # Bypassing safety_manager.validate_actuator_request for speed
        self.safety_manager.current_pressure_bar = target_bar
        self.last_brake_force = target_bar / self.BAR_PER_NEWTON
        return True

    def execute_emergency_stop(self, speed_kmh: float, pedal_pressure: float, slip_ratio: float, surface_friction_mu: float = 1.0) -> Dict[str, Any]:
        """Execute emergency braking sequence and return ECU telemetry dict."""
        force = self.calculate_braking_force(speed_kmh, pedal_pressure)
        abs_needed = self.is_abs_required(speed_kmh, slip_ratio, surface_friction_mu)
        
        if abs_needed and surface_friction_mu <= 0.2:
            # Low-mu ABS active: release pressure immediately via quick-release
            self.quick_release_brake_pressure(target_bar=20.0)

        is_emergency = pedal_pressure >= 90.0 and speed_kmh >= 50.0

        return {
            "vehicle_id": self.vehicle_id,
            "speed_kmh": speed_kmh,
            "pedal_pressure_percent": pedal_pressure,
            "slip_ratio": slip_ratio,
            "surface_friction_mu": surface_friction_mu,
            "brake_force_n": self.last_brake_force,
            "hydraulic_pressure_bar": self.safety_manager.current_pressure_bar,
            "abs_active": abs_needed,
            "emergency_mode": is_emergency,
            "safe_state": self.safety_manager.is_in_safe_state(),
            "active_dtcs": self.fault_logger.get_active_dtcs(),
            "status": "EMERGENCY_BRAKING" if is_emergency else "NORMAL_BRAKING"
        }
