"""Unit tests for ECU Brake Controller and ASIL-D Safety Manager."""

import pytest
from src.ecu_brake_controller import EcuBrakeController
from src.can_bus_simulator import VirtualCanBusSimulator
from src.brake_safety_manager import BrakeSafetyManager


def test_calculate_braking_force_zero_pressure():
    ecu = EcuBrakeController()
    force = ecu.calculate_braking_force(50.0, 0.0)
    assert force == 0.0


def test_calculate_braking_force_normal():
    ecu = EcuBrakeController()
    force = ecu.calculate_braking_force(100.0, 50.0)
    assert force > 0.0
    assert force <= ecu.MAX_BRAKE_FORCE_N


def test_abs_required_high_speed():
    ecu = EcuBrakeController()
    assert ecu.is_abs_required(130.0, 0.16) is True
    assert ecu.is_abs_required(50.0, 0.16) is False


def test_safety_manager_validation():
    mgr = BrakeSafetyManager()
    crc = mgr.compute_safety_checksum(50.0)
    valid, msg = mgr.validate_actuator_request(50.0, crc)
    assert valid is True
    assert msg == "SAFETY_VALIDATED"


def test_can_bus_simulator_frame():
    sim = VirtualCanBusSimulator()
    frame = sim.simulate_telemetry_frame(80.0, 60.0, 0.10)
    assert "crc8_checksum" in frame
    assert frame["telemetry"]["brake_force_n"] > 0
