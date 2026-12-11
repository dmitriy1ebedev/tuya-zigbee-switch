"""Host tests: accounting only, not a measured or approved physical meter."""
import ctypes as C
import os
from pathlib import Path
import random
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]
U32 = (1 << 32) - 1
U64 = (1 << 64) - 1
BASE, OK, GAP, INVALID, OVERFLOW = range(5)

class Meter(C.Structure):
    _fields_ = [("total_uwh", C.c_uint64), ("remainder", C.c_uint32),
                ("last_count", C.c_uint32), ("numerator", C.c_uint32),
                ("denominator", C.c_uint32), ("primed", C.c_bool),
                ("fault", C.c_bool)]

@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    out = tmp_path_factory.mktemp("meter") / "meter.so"
    subprocess.run([os.environ.get("CC", "cc"), "-std=c99", "-Wall", "-Wextra",
                    "-Werror", "-shared", "-fPIC", str(ROOT / "src/base_components/meter_energy.c"),
                    "-o", str(out)], check=True)
    dll = C.CDLL(str(out))
    dll.meter_energy_init.argtypes = [C.POINTER(Meter), C.c_uint32, C.c_uint32, C.c_uint64, C.c_uint32]
    dll.meter_energy_init.restype = C.c_bool
    dll.meter_energy_sample.argtypes = [C.POINTER(Meter), C.c_uint32, C.c_uint32]
    dll.meter_energy_sample.restype = C.c_int
    dll.meter_energy_invalidate.argtypes = [C.POINTER(Meter)]
    dll.meter_energy_invalidate.restype = None
    return dll

def init(lib, n=7, d=3, total=0, rem=0):
    s = Meter()
    assert lib.meter_energy_init(C.byref(s), n, d, total, rem)
    return s

def sample(lib, s, count, bound=100):
    return lib.meter_energy_sample(C.byref(s), count, bound)

def test_first_sample_is_only_baseline(lib):
    s = init(lib, total=700)
    assert sample(lib, s, 1234567) == BASE
    assert s.total_uwh == 700

def test_fractional_energy_is_retained(lib):
    s = init(lib)
    assert sample(lib, s, 0) == BASE
    for i in range(1, 4):
        assert sample(lib, s, i) == OK
    assert (s.total_uwh, s.remainder) == (7, 0)

def test_counter_wrap(lib):
    s = init(lib, n=1, d=1)
    assert sample(lib, s, U32 - 2) == BASE
    assert sample(lib, s, 2) == OK
    assert s.total_uwh == 5

def test_implausible_delta_rebaselines(lib):
    s = init(lib, n=1, d=1)
    assert sample(lib, s, 1000) == BASE
    assert sample(lib, s, 2) == GAP
    assert s.total_uwh == 0
    assert sample(lib, s, 3) == OK
    assert s.total_uwh == 1

def test_explicit_reset_preserves_fraction(lib):
    s = init(lib, total=10, rem=2)
    assert sample(lib, s, 100) == BASE
    lib.meter_energy_invalidate(C.byref(s))
    assert sample(lib, s, 1) == BASE
    assert sample(lib, s, 2) == OK
    assert (s.total_uwh, s.remainder) == (13, 0)

@pytest.mark.parametrize("n,d,r", [(0,1,0),(1,0,0),(1,2,2)])
def test_bad_calibration_rejected(lib,n,d,r):
    s = Meter()
    assert not lib.meter_energy_init(C.byref(s), n,d,0,r)
    assert sample(lib, s, 0) == INVALID

def test_invalid_bound_rebaselines(lib):
    s = init(lib)
    assert sample(lib,s,1) == BASE
    assert sample(lib,s,2,U32) == INVALID
    assert sample(lib,s,3) == BASE
    assert s.total_uwh == 0

def test_total_overflow_is_sticky(lib):
    s = init(lib,1,1,U64-1)
    assert sample(lib,s,0) == BASE
    assert sample(lib,s,2) == OVERFLOW
    assert s.total_uwh == U64-1
    assert sample(lib,s,3) == INVALID

def test_maximum_bounded_product(lib):
    s = init(lib,U32,U32-1,rem=U32-2)
    assert sample(lib,s,0) == BASE
    delta = U32//2
    assert sample(lib,s,delta,delta) == OK
    assert (s.total_uwh,s.remainder) == divmod(delta*U32+U32-2,U32-1)

def test_randomized_integer_reference(lib):
    rng = random.Random(20261211)
    for _ in range(80):
        n, d = rng.randint(1,U32), rng.randint(1,U32)
        s = init(lib,n,d)
        count = rng.randint(0,U32)
        assert sample(lib,s,count) == BASE
        exact = 0
        for _ in range(40):
            delta = rng.randrange(10001)
            count = (count + delta) & U32
            assert sample(lib,s,count,10000) == OK
            exact += delta*n
            assert (s.total_uwh,s.remainder) == divmod(exact,d)
