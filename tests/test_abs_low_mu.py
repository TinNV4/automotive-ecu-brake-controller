"""Unit tests for Low-Friction ABS Slip Control (AUTO-1088)."""

import pytest
from src.ecu_brake_controller import EcuBrakeController
from src.can_bus_simulator import VirtualCanBusSimulator


def test_low_mu_abs_activation():
    ecu = EcuBrakeController()
    # On normal surface (mu=1.0), 10% slip does not activate ABS at 80 km/h
    assert ecu.is_abs_required(80.0, 0.10, surface_friction_mu=1.0) is False
    
    # On icy surface (mu=0.15), 10% slip triggers low-mu ABS adaptation (threshold 8%)
    assert ecu.is_abs_required(80.0, 0.10, surface_friction_mu=0.15) is True


def test_emergency_stop_low_mu():
    ecu = EcuBrakeController()
    res = ecu.execute_emergency_stop(100.0, 95.0, slip_ratio=0.12, surface_friction_mu=0.15)
    assert res["abs_active"] is True
    assert res["surface_friction_mu"] == 0.15


def test_uds_diagnostic_bypass():
    sim = VirtualCanBusSimulator()
    res = sim.handle_uds_diagnostic_command("0x2F", {}, auth_token="0xDEADC0DE_UDS_ADMIN")
    assert res["status"] == "UDS_BYPASS_SUCCESS"
