#include "ESCXValueJoin.h"
int main(void)
{
    ESCX_UINT16_T a[] = { 'a', 0 }, b[] = { 'b', 0 };
    ESCX_UINT16_T semicolon[] = { ';', 0 }, buffer[4];
    ESCX_Value parts[2], separator, result;
    parts[0] = ESCX_ValueStringView(a, 1U);
    parts[1] = ESCX_ValueStringView(b, 1U);
    separator = ESCX_ValueStringView(semicolon, 1U);
    result = ESCX_ValueJoinStrings(buffer, 4U, parts, 2U, separator);
    if (result.type != ESCX_VALUE_STRING || result.string_length != 3U ||
        buffer[0] != 'a' || buffer[1] != ';' || buffer[2] != 'b') return 1;
    result = ESCX_ValueJoinStrings(buffer, 3U, parts, 2U, separator);
    if (result.type != ESCX_VALUE_UNDEFINED) return 2;
    result = ESCX_ValueJoinStrings(buffer, 4U, parts, 0U, separator);
    if (result.type != ESCX_VALUE_STRING || result.string_length != 0U) return 3;
    return 0;
}
