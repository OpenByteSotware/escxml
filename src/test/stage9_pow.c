#include "ESCXNumber.h"
#include <assert.h>
int main(void) {
 double inf=ESCX_NumberInfinity(0);
 assert(ESCX_NumberPow(1.0,inf)!=ESCX_NumberPow(1.0,inf));
 assert(ESCX_NumberPow(-1.0,inf)!=ESCX_NumberPow(-1.0,inf));
 assert(ESCX_NumberPow(2.0,inf)>DBL_MAX);
 assert(ESCX_NumberPow(0.5,inf)==0.0);
 assert(ESCX_NumberPow(0.5,-inf)>DBL_MAX);
 assert(ESCX_NumberPow(ESCX_NumberNaN(),0.0)==1.0);
 assert(ESCX_NumberPow(2.0,3.0)==8.0);
 return 0;
}
