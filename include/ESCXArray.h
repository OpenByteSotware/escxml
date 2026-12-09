#ifndef ESCX_ARRAY_H
#define ESCX_ARRAY_H
/* Stage 11 bounded array storage. C89/C90; no allocation. */
#include "ESCXValue.h"
#ifndef ESCX_ARRAY_CAPACITY
#define ESCX_ARRAY_CAPACITY 16U
#endif
#if ESCX_ARRAY_CAPACITY < 1
#error ESCX_ARRAY_CAPACITY must be positive
#endif
typedef struct ESCX_Array {
    ESCX_UINT16_T length;
    ESCX_Value elements[ESCX_ARRAY_CAPACITY];
} ESCX_Array;
static void ESCX_ArrayInit(ESCX_Array *a) {
    ESCX_UINT16_T i;
    a->length=0U;
    for(i=0U;i<(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY;++i) a->elements[i]=ESCX_ValueUndefined();
}
static ESCX_BOOL_T ESCX_ArraySetLength(ESCX_Array *a, ESCX_UINT16_T length) {
    ESCX_UINT16_T i;
    if(length>(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY) return ESCX_FALSE;
    if(length<a->length) for(i=length;i<a->length;++i) a->elements[i]=ESCX_ValueUndefined();
    if(length>a->length) for(i=a->length;i<length;++i) a->elements[i]=ESCX_ValueUndefined();
    a->length=length;
    return ESCX_TRUE;
}
/* Stage 21: bounded, alias-safe concatenation and in-place reversal. */
static ESCX_BOOL_T ESCX_ArrayConcat(ESCX_Array *dst, const ESCX_Array *left, const ESCX_Array *right) {
    ESCX_Array temp;
    ESCX_UINT16_T i;
    if(!dst || !left || !right) return ESCX_FALSE;
    if((unsigned long)left->length+(unsigned long)right->length > (unsigned long)ESCX_ARRAY_CAPACITY) return ESCX_FALSE;
    ESCX_ArrayInit(&temp);
    for(i=0U;i<left->length;++i) temp.elements[i]=left->elements[i];
    for(i=0U;i<right->length;++i) temp.elements[(ESCX_UINT16_T)(left->length+i)]=right->elements[i];
    temp.length=(ESCX_UINT16_T)(left->length+right->length);
    *dst=temp;
    return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArrayReverse(ESCX_Array *array) {
    ESCX_UINT16_T i;
    ESCX_Value tmp;
    if(!array) return ESCX_FALSE;
    for(i=0U;i<(ESCX_UINT16_T)(array->length/2U);++i) {
        tmp=array->elements[i];
        array->elements[i]=array->elements[(ESCX_UINT16_T)(array->length-1U-i)];
        array->elements[(ESCX_UINT16_T)(array->length-1U-i)]=tmp;
    }
    return ESCX_TRUE;
}
/* Stage 20: copy [start,end) into independent fixed-capacity storage. */
static ESCX_UINT16_T ESCX_ArraySliceBound(double value, ESCX_UINT16_T length) {
    double n;
    if(value != value) return 0U;
    if(value >= (double)length) return length;
    if(value <= -(double)length) return 0U;
    n = value < 0.0 ? (double)length + value : value;
    if(n < 0.0) n = 0.0;
    return (ESCX_UINT16_T)n;
}
static ESCX_BOOL_T ESCX_ArraySlice(ESCX_Array *dst, const ESCX_Array *src,
                                    double start, double end) {
    ESCX_UINT16_T first, last, i, count;
    ESCX_Array temp;
    if(!dst || !src) return ESCX_FALSE;
    first=ESCX_ArraySliceBound(start,src->length);
    last=ESCX_ArraySliceBound(end,src->length);
    if(last<first) last=first;
    count=(ESCX_UINT16_T)(last-first);
    if(count>(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY) return ESCX_FALSE;
    ESCX_ArrayInit(&temp);
    for(i=0U;i<count;++i) temp.elements[i]=src->elements[(ESCX_UINT16_T)(first+i)];
    temp.length=count;
    *dst=temp;
    return ESCX_TRUE;
}
/* Stage 22: bounded in-place array operations, with preflight capacity checks. */
static ESCX_BOOL_T ESCX_ArrayFill(ESCX_Array *a, ESCX_Value value, double start, double end) {
    ESCX_UINT16_T i, lo=ESCX_ArraySliceBound(start,a->length), hi=ESCX_ArraySliceBound(end,a->length);
    for(i=lo;i<hi;++i) a->elements[i]=value;
    return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArrayCopyWithin(ESCX_Array *a,double target,double start,double end) {
    ESCX_UINT16_T dst=ESCX_ArraySliceBound(target,a->length),src=ESCX_ArraySliceBound(start,a->length),last=ESCX_ArraySliceBound(end,a->length),n,i;
    ESCX_Value temp[ESCX_ARRAY_CAPACITY];
    if(last<src)last=src;
    n=(ESCX_UINT16_T)(last-src);
    if(n>a->length-dst)n=(ESCX_UINT16_T)(a->length-dst);
    for(i=0U;i<n;++i)temp[i]=a->elements[src+i];
    for(i=0U;i<n;++i)a->elements[dst+i]=temp[i];
    return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArraySplice(ESCX_Array *removed,ESCX_Array *a,double start,double delete_count,const ESCX_Value *items,ESCX_UINT16_T item_count) {
    ESCX_UINT16_T i,pos=ESCX_ArraySliceBound(start,a->length),count,tail;
    ESCX_Array tmp,old;
    if(!(delete_count>=0.0))delete_count=0.0;
    count=(delete_count>=(double)(a->length-pos))?(ESCX_UINT16_T)(a->length-pos):(ESCX_UINT16_T)delete_count;
    if(item_count>ESCX_ARRAY_CAPACITY || a->length-count+item_count>ESCX_ARRAY_CAPACITY)return ESCX_FALSE;
    if(removed==a)return ESCX_FALSE;
    old=*a;tmp=*a;
    for(i=0U;i<count;++i)tmp.elements[i]=old.elements[pos+i];
    tmp.length=count;
    tail=(ESCX_UINT16_T)(old.length-pos-count);
    for(i=0U;i<tail;++i)a->elements[pos+item_count+i]=old.elements[pos+count+i];
    for(i=0U;i<item_count;++i)a->elements[pos+i]=items[i];
    a->length=(ESCX_UINT16_T)(pos+item_count+tail);
    *removed=tmp;
    return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArraySortNumeric(ESCX_Array *a) {
    ESCX_UINT16_T i,j; ESCX_Value v;
    for(i=1U;i<a->length;++i) {
        v=a->elements[i];j=i;
        while(j>0U && ESCX_ValueToNumber(a->elements[j-1U])>ESCX_ValueToNumber(v)) {
            a->elements[j]=a->elements[j-1U];--j;
        }
        a->elements[j]=v;
    }
    return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArrayGet(const ESCX_Array *a, ESCX_UINT16_T index, ESCX_Value *out) {
    if(index>=a->length) { *out=ESCX_ValueUndefined(); return ESCX_FALSE; }
    *out=a->elements[index]; return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArraySet(ESCX_Array *a, ESCX_UINT16_T index, ESCX_Value value) {
    ESCX_UINT16_T i;
    if(index>=(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY) return ESCX_FALSE;
    if(index>=a->length) {
        for(i=a->length;i<index;++i) a->elements[i]=ESCX_ValueUndefined();
        a->length=(ESCX_UINT16_T)(index+1U);
    }
    a->elements[index]=value; return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ArrayPush(ESCX_Array *a, ESCX_Value value) {
    if(a->length>=(ESCX_UINT16_T)ESCX_ARRAY_CAPACITY) return ESCX_FALSE;
    a->elements[a->length++]=value; return ESCX_TRUE;
}
static ESCX_Value ESCX_ArrayPop(ESCX_Array *a) {
    ESCX_Value v;
    if(a->length==0U) return ESCX_ValueUndefined();
    --a->length; v=a->elements[a->length]; a->elements[a->length]=ESCX_ValueUndefined(); return v;
}
/* Checked numeric index: no wraparound or silent truncation. */
static ESCX_BOOL_T ESCX_ArraySetNumber(ESCX_Array *a, double index, ESCX_Value value) {
    if (!(index >= 0.0 && index < (double)ESCX_ARRAY_CAPACITY)) return ESCX_FALSE;
    if (index != (double)((ESCX_UINT16_T)index)) return ESCX_FALSE;
    return ESCX_ArraySet(a, (ESCX_UINT16_T)index, value);
}
static ESCX_Value ESCX_ArrayAt(const ESCX_Array *a, double index) {
 ESCX_Value v;
 if(index<0.0 || index>=((double)a->length) || index!=floor(index)) return ESCX_ValueUndefined();
 ESCX_ArrayGet(a,(ESCX_UINT16_T)index,&v); return v;
}

/* Stage 15: bounded numeric array operations. */
static double ESCX_ArrayPushNumber(ESCX_Array *a,double x) { if(!ESCX_ArrayPush(a,ESCX_ValueNumber(x))) return -1.0; return (double)a->length; }
static double ESCX_ArrayPopNumber(ESCX_Array *a) { if(!a->length) return ESCX_ValueToNumber(ESCX_ValueUndefined()); return ESCX_ValueToNumber(ESCX_ArrayPop(a)); }
static double ESCX_ArrayShiftNumber(ESCX_Array *a) { ESCX_UINT16_T i; double x; if(!a->length) return ESCX_ValueToNumber(ESCX_ValueUndefined()); x=ESCX_ValueToNumber(a->elements[0]); for(i=1U;i<a->length;++i) a->elements[i-1U]=a->elements[i]; --a->length; a->elements[a->length]=ESCX_ValueUndefined(); return x; }
static double ESCX_ArrayUnshiftNumber(ESCX_Array *a,double x) { ESCX_UINT16_T i; if(a->length>=ESCX_ARRAY_CAPACITY) return -1.0; for(i=a->length;i>0U;--i) a->elements[i]=a->elements[i-1U]; a->elements[0]=ESCX_ValueNumber(x); ++a->length; return (double)a->length; }
/* Stage 19: ECMAScript ToIntegerOrInfinity-style bounded search positions. */
static double ESCX_ArraySearchStart(double from, ESCX_UINT16_T length) {
    double n;
    if (from != from) return 0.0;
    if (from >= (double)length) return (double)length;
    if (from <= -(double)length) return 0.0;
    n = from < 0.0 ? ceil(from) : floor(from);
    if (n < 0.0) n += (double)length;
    return n;
}
static double ESCX_ArrayIndexOfNumberFrom(const ESCX_Array *a, double needle, double from) {
    ESCX_UINT16_T i;
    if (needle != needle) return -1.0;
    for (i = (ESCX_UINT16_T)ESCX_ArraySearchStart(from, a->length); i < a->length; ++i) {
        ESCX_Value v = a->elements[i];
        if (v.type == ESCX_VALUE_NUMBER && v.number_value == needle) return (double)i;
    }
    return -1.0;
}
static double ESCX_ArrayLastIndexOfNumberFrom(const ESCX_Array *a, double needle, double from) {
    ESCX_UINT16_T i;
    double n;
    if (!a->length || needle != needle || from != from) {
        if (!a->length || needle != needle) return -1.0;
    }
    if (from < 0.0) {
        if (from <= -(double)a->length) return -1.0;
        n = ceil(from) + (double)a->length;
    } else n = floor(from);
    if (n >= (double)a->length) n = (double)a->length - 1.0;
    if (n < 0.0) return -1.0;
    for (i = (ESCX_UINT16_T)(n + 1.0); i > 0U; --i) {
        ESCX_Value v = a->elements[i - 1U];
        if (v.type == ESCX_VALUE_NUMBER && v.number_value == needle) return (double)(i - 1U);
    }
    return -1.0;
}
static ESCX_BOOL_T ESCX_ArrayIncludesNumberFrom(const ESCX_Array *a, double needle, double from) {
    ESCX_UINT16_T i;
    for (i = (ESCX_UINT16_T)ESCX_ArraySearchStart(from, a->length); i < a->length; ++i) {
        ESCX_Value v = a->elements[i];
        if (v.type == ESCX_VALUE_NUMBER &&
            (v.number_value == needle || (v.number_value != v.number_value && needle != needle))) return ESCX_TRUE;
    }
    return ESCX_FALSE;
}
static double ESCX_ArrayIndexOfNumber(const ESCX_Array *a, double needle) { return ESCX_ArrayIndexOfNumberFrom(a,needle,0.0); }
static double ESCX_ArrayLastIndexOfNumber(const ESCX_Array *a, double needle) { return ESCX_ArrayLastIndexOfNumberFrom(a,needle,(double)a->length); }
static ESCX_BOOL_T ESCX_ArrayIncludesNumber(const ESCX_Array *a, double needle) { return ESCX_ArrayIncludesNumberFrom(a,needle,0.0); }

#endif
