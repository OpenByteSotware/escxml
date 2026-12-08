#include "ESCXArray.h"
int main(void) {
    ESCX_Array a; ESCX_Value v; ESCX_UINT16_T i;
    ESCX_ArrayInit(&a);
    if(a.length!=0U || ESCX_ArrayPop(&a).type!=ESCX_VALUE_UNDEFINED) return 1;
    if(!ESCX_ArraySet(&a,3U,ESCX_ValueNumber(7.0))) return 2;
    if(a.length!=4U || a.elements[1].type!=ESCX_VALUE_UNDEFINED) return 3;
    if(!ESCX_ArrayGet(&a,3U,&v) || v.number_value!=7.0) return 4;
    if(ESCX_ArrayGet(&a,4U,&v) || v.type!=ESCX_VALUE_UNDEFINED) return 5;
    if(!ESCX_ArraySetLength(&a,1U) || a.elements[3].type!=ESCX_VALUE_UNDEFINED) return 6;
    for(i=a.length;i<(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY;++i)
        if(!ESCX_ArrayPush(&a,ESCX_ValueNumber((double)i))) return 7;
    if(ESCX_ArrayPush(&a,ESCX_ValueNumber(99.0))) return 8;
    if(ESCX_ArraySet(&a,(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY,ESCX_ValueNumber(1.0))) return 9;
    if(ESCX_ArrayPop(&a).number_value!=(double)(ESCX_ARRAY_CAPACITY-1U)) return 10;
    if(!ESCX_ArraySetLength(&a,0U) || a.length!=0U) return 11;
    return 0;
}
