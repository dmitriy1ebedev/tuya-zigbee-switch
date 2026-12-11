#ifndef METER_ENERGY_H
#define METER_ENERGY_H
#include <stdbool.h>
#include <stdint.h>

/* Experimental, hardware-independent pulse accounting. No GPIO or relay I/O. */
typedef struct {
    uint64_t total_uwh;
    uint32_t remainder, last_count, numerator, denominator;
    bool primed, fault;
} meter_energy_t;

typedef enum {
    METER_ENERGY_BASELINE, METER_ENERGY_OK, METER_ENERGY_GAP,
    METER_ENERGY_INVALID, METER_ENERGY_OVERFLOW
} meter_energy_result_t;

/* Calibration: numerator/denominator micro-watt-hours per pulse. */
bool meter_energy_init(meter_energy_t *s, uint32_t numerator,
                       uint32_t denominator, uint64_t total_uwh,
                       uint32_t remainder);
/* Call on a known interruption or reset before accepting another sample. */
void meter_energy_invalidate(meter_energy_t *s);
/* max_delta is a caller-validated bound for the elapsed sample interval. */
meter_energy_result_t meter_energy_sample(meter_energy_t *s, uint32_t count,
                                          uint32_t max_delta);
#endif
