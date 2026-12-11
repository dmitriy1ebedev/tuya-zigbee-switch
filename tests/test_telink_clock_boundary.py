"""Compile the actual Telink HAL with a fake raw clock; no radio or hardware."""
import os
from pathlib import Path
import random
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]
MOD = 1 << 32

@pytest.fixture(scope="module")
def harness(tmp_path_factory):
    p = tmp_path_factory.mktemp("clock_boundary")
    (p / "tl_common.h").write_text("""#include <stdint.h>
#define CLOCK_16M_SYS_TIMER_CLK_1MS 16000u
extern uint32_t raw;
static inline uint32_t clock_time(void) { return raw; }
""")
    (p / "main.c").write_text("""#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include "hal/timer.h"
uint32_t raw;
int main(void) {
    while (scanf("%" SCNu32, &raw) == 1)
        printf("%" PRIu32 "\\n", hal_millis());
    return 0;
}
""")
    exe = p / "clock"
    subprocess.run([os.environ.get("CC", "cc"), "-std=c99", "-Wall", "-Wextra", "-Werror",
                    "-I", str(p), "-I", str(ROOT / "src"), str(p / "main.c"),
                    str(ROOT / "src/telink/hal/timer.c"), "-o", str(exe)], check=True)
    return exe

def verify(harness, deltas):
    total = 0
    raw, expected = [], []
    for delta in deltas:
        total += delta
        raw.append(str(total % MOD))
        expected.append((total // 16000) % MOD)
    out = subprocess.run([str(harness)], input="\n".join(raw) + "\n", text=True,
                         capture_output=True, check=True)
    assert list(map(int, out.stdout.split())) == expected

def test_remainder_plus_delta_crosses_uint32(harness):
    verify(harness, [15999, MOD - 1, 1, 2, 16000])

def test_random_subwrap_intervals(harness):
    rng = random.Random(8258)
    verify(harness, [rng.randrange(MOD) for _ in range(5000)])

def test_milliseconds_wrap(harness):
    verify(harness, [MOD - 1] * 16005)
