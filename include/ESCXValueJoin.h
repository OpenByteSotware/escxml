#ifndef ESCX_VALUE_JOIN_H
#define ESCX_VALUE_JOIN_H
#include "ESCXValue.h"
/* Fixed-storage join of UTF-16 strings. No allocation; failure is explicit.
 * Caller owns destination and must retain it while the returned view is used.
 * Empty array returns an empty string. This is a bounded string-only subset
 * of ECMAScript Array.prototype.join, not generic ToString conversion. */
static ESCX_Value ESCX_ValueJoinStrings(ESCX_UINT16_T *destination,
    ESCX_UINT16_T capacity, const ESCX_Value *items,
    ESCX_UINT16_T count, ESCX_Value separator)
{
    ESCX_UINT16_T i, j, used;
    unsigned long required = 1UL;
    if (destination == (ESCX_UINT16_T *)0 || capacity == 0U ||
        (count != 0U && items == (const ESCX_Value *)0) ||
        separator.type != ESCX_VALUE_STRING)
        return ESCX_ValueUndefined();
    /* Validate every input and total size before modifying destination. */
    if (separator.string_length != 0U && separator.string_value == (const ESCX_UINT16_T *)0)
        return ESCX_ValueUndefined();
    for (i = 0U; i < count; ++i) {
        if (items[i].type != ESCX_VALUE_STRING ||
            (items[i].string_length != 0U && items[i].string_value == (const ESCX_UINT16_T *)0))
            return ESCX_ValueUndefined();
        required += (unsigned long)items[i].string_length;
        if (i != 0U) required += (unsigned long)separator.string_length;
        if (required > (unsigned long)capacity) return ESCX_ValueUndefined();
    }
    used = 0U;
    destination[0] = 0U;
    for (i = 0U; i < count; ++i) {
        ESCX_Value part = items[i];
        if (i != 0U) {
            for (j = 0U; j < separator.string_length; ++j) {
                if ((unsigned long)used + 1UL >= (unsigned long)capacity)
                    return ESCX_ValueUndefined();
                destination[used++] = separator.string_value[j];
            }
        }
        for (j = 0U; j < part.string_length; ++j) {
            if ((unsigned long)used + 1UL >= (unsigned long)capacity)
                return ESCX_ValueUndefined();
            destination[used++] = part.string_value[j];
        }
    }
    destination[used] = 0U;
    return ESCX_ValueStringView(destination, used);
}
#endif
