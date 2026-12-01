#ifndef ESCX_NUMBER_H
#define ESCX_NUMBER_H
#include <float.h>
#include <math.h>
#if FLT_RADIX != 2 || DBL_MANT_DIG != 53 || DBL_MAX_EXP != 1024
#error ESCX Number requires binary64 double
#endif
/* C90 compatible, local to each generated machine. */
static double ESCX_NumberNaN(void) { volatile double z=0.0; return z/z; }
static double ESCX_NumberInfinity(int negative) { volatile double x=DBL_MAX; volatile double two=2.0; double inf=x*two; return negative?-inf:inf; }
static int ESCX_NumberNegative(double x) { if(x==0.0) { volatile double z=x; return (1.0/z)<0.0; } return x<0.0; }
static double ESCX_NumberDivide(double a,double b) {
 if(a!=a || b!=b) return ESCX_NumberNaN();
 if(b==0.0) { if(a==0.0)return ESCX_NumberNaN(); return ESCX_NumberInfinity(ESCX_NumberNegative(a)!=ESCX_NumberNegative(b)); }
 return a/b;
}
/* fmod follows truncation-toward-zero remainder for finite binary64 values. */
#define ESCX_NumberRemainder(a,b) fmod((a),(b))
#endif
