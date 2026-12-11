"""Integration tests with synthetic pin assignments; no radio or hardware."""
import pytest
from tests.client import StubProc
from tests.conftest import Device

CFG = "Test;Meter;SA0u;RB0;EC3C4B4;"
EM = 0x0B04
MT = 0x0702

def read(p, ep, cluster, attr):
    return p.exec(f"zcl_read {ep} 0x{cluster:04X} 0x{attr:04X}")

def test_metering_on_relay_endpoint():
    with StubProc(device_config=CFG) as p:
        assert read(p,2,EM,0x0505).ok
        assert read(p,2,MT,0).ok
        assert not read(p,1,EM,0x0505).ok
        assert read(p,2,6,0).ok
        assert read(p,1,0,4).ok

@pytest.mark.parametrize("token", ["EC3C4B4x", "EC3C4C3", "ECzC4B4", "EC3C4B0", "EC3C4A0", "EC3C4B4;EC5C6B5"])
def test_invalid_meter_configuration_is_not_exposed(token):
    with StubProc(device_config=f"Test;Meter;SA0u;RB0;{token};") as p:
        for ep in (1,2):
            assert not read(p,ep,EM,0x0505).ok
            assert not read(p,ep,MT,0).ok
        assert read(p,2,6,0).ok

def test_stock_shape_without_meter_stays_unchanged():
    with StubProc(device_config="Test;Meter;SA0u;RB0;") as p:
        assert read(p,2,6,0).ok
        assert not read(p,2,EM,0x0505).ok

def test_meter_and_power_cycle_coexist():
    import struct
    with StubProc(device_config=CFG) as p:
        d=Device(p)
        d.call_zigbee_cmd(2,6,1)
        assert d.get_gpio("B0",refresh=True)
        d.call_zigbee_cmd(2,6,0xf0,payload=struct.pack("<I",1))
        assert not d.get_gpio("B0",refresh=True)
        d.step_time(10000)
        assert d.get_gpio("B0",refresh=True)
        assert read(p,2,EM,0x0505).ok
