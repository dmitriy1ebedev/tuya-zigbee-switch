"""Simulator-only power cycle prototype. No OTA or radio operation."""
import struct
from pathlib import Path
import pytest
from tests.client import StubProc
from tests.conftest import Device
from tests.zcl_consts import ZCL_CLUSTER_ON_OFF, ZCL_CMD_ONOFF_ON, ZCL_CMD_ONOFF_OFF, ZCL_CMD_ON_WITH_TIMED_OFF

CFG = "X;Y;SA0u;RB0;"
EP = 2
CMD = 0xF0
def run(d, seq=1, expected="PROCESSED"):
    d.call_zigbee_cmd(EP, ZCL_CLUSTER_ON_OFF, CMD, payload=struct.pack("<I",seq), expected_result=expected)

def on(d):
    d.call_zigbee_cmd(EP,ZCL_CLUSTER_ON_OFF,ZCL_CMD_ONOFF_ON)
def off(d):
    d.call_zigbee_cmd(EP,ZCL_CLUSTER_ON_OFF,ZCL_CMD_ONOFF_OFF)
def state(d):
    return d.get_gpio("B0",refresh=True)

@pytest.fixture
def dev():
    with StubProc(device_config=CFG) as proc:
        yield Device(proc)

def test_autonomous_ten_seconds(dev):
    on(dev)
    run(dev)
    assert not state(dev)
    dev.step_time(9999)
    assert not state(dev)
    dev.step_time(1)
    assert state(dev)

def test_duplicate_does_not_extend(dev):
    on(dev)
    run(dev)
    dev.step_time(8000)
    run(dev)
    dev.step_time(1999)
    assert not state(dev)
    dev.step_time(1)
    assert state(dev)
    run(dev)
    assert state(dev)

def test_new_request_during_pending_rejected(dev):
    on(dev)
    run(dev, 3)
    dev.step_time(5000)
    run(dev,4,"ACTION_DENIED")
    dev.step_time(5000)
    assert state(dev)
    run(dev,2,"ACTION_DENIED")
    assert state(dev)

def test_off_device_not_energized(dev):
    off(dev)
    run(dev,1,"ACTION_DENIED")
    dev.step_time(11000)
    assert not state(dev)

def test_manual_off_overrides(dev):
    on(dev)
    run(dev)
    dev.step_time(1000)
    off(dev)
    dev.step_time(10000)
    assert not state(dev)

def test_manual_on_overrides(dev):
    on(dev)
    run(dev)
    dev.step_time(1000)
    on(dev)
    assert state(dev)
    dev.step_time(10000)
    assert state(dev)

def test_pending_standard_timer_rejected(dev):
    on(dev)
    dev.call_zigbee_cmd(EP,ZCL_CLUSTER_ON_OFF,ZCL_CMD_ON_WITH_TIMED_OFF,payload_bytes=[0,100,0,0,0])
    run(dev,1,"ACTION_DENIED")
    dev.step_time(10000)
    assert not state(dev)

def test_reboot_recovers_pending():
    with StubProc(device_config=CFG) as proc:
        d=Device(proc)
        on(d)
        run(d,5)
        assert not state(d)
    with StubProc(device_config=CFG) as proc:
        d=Device(proc)
        assert state(d)
        run(d,5)
        assert state(d)

def test_corrupt_record_disables_cycle():
    p=Path("stub_nvm_data")
    p.mkdir(exist_ok=True)
    (p/"item_28.bin").write_bytes(b"bad")
    with StubProc(device_config=CFG) as proc:
        d=Device(proc)
        on(d)
        run(d,1,"ACTION_DENIED")
        assert state(d)

def test_malformed_payload(dev):
    on(dev)
    dev.call_zigbee_cmd(EP,ZCL_CLUSTER_ON_OFF,CMD,payload_bytes=[1,2],expected_result="MALFORMED_COMMAND")
    assert state(dev)

def test_zero_token(dev):
    on(dev)
    run(dev,0,"INVALID_VALUE")
    assert state(dev)

def test_clock_wrap(dev):
    on(dev)
    dev.step_time(2147480000)
    dev.step_time(2147480000)
    run(dev)
    assert not state(dev)
    dev.step_time(9999)
    assert not state(dev)
    dev.step_time(1)
    assert state(dev)
