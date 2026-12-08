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
/* ECMAScript % uses truncation-toward-zero, not floor modulo.
   Handle exceptional operands before fmod to avoid a C library domain error.
   Return the dividend unchanged for an infinite divisor or zero dividend,
   preserving the sign of zero. */
static double ESCX_NumberRemainder(double a, double b) {
 if (a!=a || b!=b) return ESCX_NumberNaN();
 if (b==0.0 || (a>DBL_MAX || a< -DBL_MAX)) return ESCX_NumberNaN();
 if (a==0.0 || b>DBL_MAX || b< -DBL_MAX) return a;
 return fmod(a,b);
}
/* Odd integer detection without converting a double to a potentially
   narrower integer type. Values >= 2^53 cannot represent odd integers. */
static int ESCX_NumberOddInteger(double x) {
 double a=fabs(x);
 if (a>=9007199254740992.0 || a!=floor(a)) return 0;
 return fmod(a,2.0)==1.0;
}
/* ECMAScript exponentiation: unlike C pow, 1**Infinity and (-1)**Infinity
   are NaN. Zero exponent wins even when the base is NaN. */
static double ESCX_NumberPow(double a, double b) {
 double magnitude;
 int odd;
 if (b==0.0) return 1.0;
 if (b!=b || a!=a) return ESCX_NumberNaN();
 magnitude=fabs(a);
 if (b>DBL_MAX || b< -DBL_MAX) {
  if (magnitude==1.0) return ESCX_NumberNaN();
  if (magnitude>1.0) return b>0.0 ? ESCX_NumberInfinity(0) : 0.0;
  return b>0.0 ? 0.0 : ESCX_NumberInfinity(0);
 }
 odd=ESCX_NumberOddInteger(b);
 if (a==0.0) {
  if (b>0.0) return (ESCX_NumberNegative(a) && odd) ? -0.0 : 0.0;
  return ESCX_NumberInfinity(ESCX_NumberNegative(a) && odd);
 }
 if (a>DBL_MAX || a< -DBL_MAX) {
  if (b>0.0) return ESCX_NumberInfinity(a<0.0 && odd);
  return (a<0.0 && odd) ? -0.0 : 0.0;
 }
 if (a<0.0 && b!=floor(b)) return ESCX_NumberNaN();
 return pow(a,b);
}

#endif
