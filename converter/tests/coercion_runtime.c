#include "ESCXValue.h"
#include <string.h>
#include <stdio.h>
static int check(ESCX_Value v,const char* expected){ESCX_UINT16_T b[128],n=0U;unsigned int i;b[0]=0U;if(!ESCX_ValueAppendCoerced(b,128U,&n,v,0U))return 0;if(n!=strlen(expected))return 0;for(i=0U;i<n;++i)if(b[i]!=(unsigned char)expected[i])return 0;return 1;}
int main(void){ESCX_Value a[4],nested[2];ESCX_UINT16_T b[4],n=0U;a[0]=ESCX_ValueNumber(12.5);a[1]=ESCX_ValueNull();a[2]=ESCX_ValueObject();a[3]=ESCX_ValueBoolean(1);nested[0]=ESCX_ValueNumber(1.0);nested[1]=ESCX_ValueArrayView(a,4U);if(!check(ESCX_ValueNumber(-0.0),"0"))return 1;if(!check(ESCX_ValueNumber(12.5),"12.5"))return 2;if(!check(ESCX_ValueObject(),"[object Object]"))return 3;if(!check(ESCX_ValueArrayView(a,4U),"12.5,,[object Object],true"))return 4;if(!check(ESCX_ValueArrayView(nested,2U),"1,12.5,,[object Object],true"))return 5;if(ESCX_ValueAppendCoerced(b,4U,&n,ESCX_ValueObject(),0U))return 6;puts("coercion PASS");return 0;}
