#include "meter_energy.h"
#include <stddef.h>

/* No 64-bit division runtime dependency on TC32. */
static uint64_t divmod_u64_u32(uint64_t n, uint32_t d, uint32_t *r) {
    uint64_t q = 0, rem = 0;
    for (unsigned i = 0; i < 64; ++i) {
        rem = (rem << 1) | (n >> 63);
        n <<= 1;
        q <<= 1;
        if (rem >= d) {
            rem -= d;
            q |= 1;
        }
    }
    *r = (uint32_t)rem;
    return q;
}

bool meter_energy_init(meter_energy_t *s, uint32_t numerator,
                       uint32_t denominator, uint64_t total_uwh,
                       uint32_t remainder) {
    if (!s) return false;
    *s = (meter_energy_t){0};
    if (!numerator || !denominator || remainder >= denominator) {
        s->fault = true;
        return false;
    }
    s->numerator = numerator;
    s->denominator = denominator;
    s->total_uwh = total_uwh;
    s->remainder = remainder;
    return true;
}

void meter_energy_invalidate(meter_energy_t *s) {
    if (s) s->primed = false;
}

meter_energy_result_t meter_energy_sample(meter_energy_t *s, uint32_t count,
                                          uint32_t max_delta) {
    if (!s || s->fault || !s->numerator || !s->denominator ||
        s->remainder >= s->denominator || max_delta > UINT32_MAX / 2) {
        meter_energy_invalidate(s);
        return METER_ENERGY_INVALID;
    }
    if (!s->primed) {
        s->last_count = count;
        s->primed = true;
        return METER_ENERGY_BASELINE;
    }
    uint32_t delta = count - s->last_count;
    s->last_count = count;
    if (delta > max_delta) return METER_ENERGY_GAP;
    /* The half-range bound makes delta*numerator+remainder fit uint64_t. */
    uint64_t n = (uint64_t)delta * s->numerator + s->remainder;
    uint32_t rem;
    uint64_t increment = divmod_u64_u32(n, s->denominator, &rem);
    if (increment > UINT64_MAX - s->total_uwh) {
        s->fault = true;
        return METER_ENERGY_OVERFLOW;
    }
    s->total_uwh += increment;
    s->remainder = rem;
    return METER_ENERGY_OK;
}
