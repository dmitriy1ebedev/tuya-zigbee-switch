#include "hal/timer.h"
#pragma pack(push, 1)
#include "tl_common.h"
#pragma pack(pop)
#include <stdint.h>

// Accumulate modulo-32-bit tick deltas. The caller must poll more often
// than the hardware wrap period (268.435456 s at 16 MHz).
uint32_t hal_millis() {
    static uint32_t last_tick  = 0;
    static uint32_t rest_ticks = 0;
    static uint32_t millis     = 0;

    uint32_t now = clock_time();
    uint32_t delta = now - last_tick;
    last_tick = now;
    // Divide before adding the remainder: delta + rest_ticks may overflow.
    millis += delta / CLOCK_16M_SYS_TIMER_CLK_1MS;
    rest_ticks += delta % CLOCK_16M_SYS_TIMER_CLK_1MS;
    millis += rest_ticks / CLOCK_16M_SYS_TIMER_CLK_1MS;
    rest_ticks %= CLOCK_16M_SYS_TIMER_CLK_1MS;
    return millis;
}
