#include "ESCXNumber.h"
#include <assert.h>
#include <float.h>
int main(void) {
 double n=ESCX_NumberNaN();
 double inf=ESCX_NumberInfinity(0);
 double negzero=-0.0;
 assert(ESCX_NumberPow(-2.0,0.5)!=ESCX_NumberPow(-2.0,0.5));
 assert(ESCX_NumberPow(-2.0,3.0)==-8.0);
 assert(ESCX_NumberPow(-2.0,4.0)==16.0);
 assert(ESCX_NumberPow(n,0.0)==1.0);
 assert(ESCX_NumberPow(-1.0,inf)!=ESCX_NumberPow(-1.0,inf));
 assert(ESCX_NumberPow(negzero,-3.0)<-DBL_MAX);
 assert(ESCX_NumberPow(negzero,-2.0)>DBL_MAX);
 assert(ESCX_NumberPow(negzero,3.0)==0.0 && ESCX_NumberNegative(ESCX_NumberPow(negzero,3.0)));
 assert(ESCX_NumberPow(negzero,2.0)==0.0 && !ESCX_NumberNegative(ESCX_NumberPow(negzero,2.0)));
 assert(ESCX_NumberPow(-inf,3.0)<-DBL_MAX);
 assert(ESCX_NumberPow(-inf,-3.0)==0.0 && ESCX_NumberNegative(ESCX_NumberPow(-inf,-3.0)));
 assert(!ESCX_NumberOddInteger(9007199254740992.0));
 return 0;
}
