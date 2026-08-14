"""Unit Tests for Automotive ECU Brake Controller & ABS Module."""

import pytest
from src.ecu_brake_controller import EcuBrakeController


def test_brake_force_zero_pedal():
    ecu = EcuBrakeController()
    force = ecu.calculate_braking_force(speed_kmh=80.0, pedal_pressure=0.0)
    assert force == 0.0


def test_brake_force_normal_braking():
    ecu = EcuBrakeController()
    force = ecu.calculate_braking_force(speed_kmh=100.0, pedal_pressure=50.0)
    # 50% pressure = 6000 N base * 1.15 speed factor = 6900 N
    assert force == 6900.0


def test_abs_required_low_speed():
    ecu = EcuBrakeController()
    # Speed below 10 km/h should NOT trigger ABS even if slip is high
    assert ecu.is_abs_required(speed_kmh=8.0, slip_ratio=0.30) is False


def test_abs_required_high_slip():
    ecu = EcuBrakeController()
    # Speed > 10 km/h and slip >= 0.20 should trigger ABS
    assert ecu.is_abs_required(speed_kmh=60.0, slip_ratio=0.25) is True


def test_emergency_braking_telemetry():
    ecu = EcuBrakeController()
    telemetry = ecu.execute_emergency_stop(speed_kmh=120.0, pedal_pressure=95.0, slip_ratio=0.22)
    assert telemetry["emergency_mode"] is True
    assert telemetry["abs_active"] is True
    assert telemetry["status"] == "EMERGENCY_BRAKING"


def test_abs_required_high_speed_auto_1042():
    """Verify AUTO-1042 fix: At speeds >= 120 km/h, slip ratio 0.16 triggers ABS modulation."""
    ecu = EcuBrakeController()
    assert ecu.is_abs_required(speed_kmh=130.0, slip_ratio=0.16) is True
    assert ecu.is_abs_required(speed_kmh=100.0, slip_ratio=0.16) is False
