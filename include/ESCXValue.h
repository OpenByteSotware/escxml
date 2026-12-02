#ifndef ESCX_VALUE_H
#define ESCX_VALUE_H
#include "ESCXNumber.h"
#include "DataTypes.h"
#include <string.h>
#ifndef ESCX_VALUE_STRING_CAPACITY
#define ESCX_VALUE_STRING_CAPACITY 64U
#endif
typedef enum ESCX_ValueType { ESCX_VALUE_UNDEFINED=0, ESCX_VALUE_NULL=1, ESCX_VALUE_BOOLEAN=2, ESCX_VALUE_NUMBER=3, ESCX_VALUE_STRING=4 } ESCX_ValueType;
typedef struct ESCX_Value { ESCX_BYTE_T type; ESCX_BOOL_T boolean_value; double number_value; const char* string_value; ESCX_UINT16_T string_length; } ESCX_Value;
static ESCX_Value ESCX_ValueUndefined(void){ESCX_Value v;v.type=ESCX_VALUE_UNDEFINED;v.boolean_value=ESCX_FALSE;v.number_value=0.0;v.string_value=(const char*)0;v.string_length=0U;return v;}
static ESCX_Value ESCX_ValueNull(void){ESCX_Value v;v.type=ESCX_VALUE_NULL;v.boolean_value=ESCX_FALSE;v.number_value=0.0;v.string_value=(const char*)0;v.string_length=0U;return v;}
static ESCX_Value ESCX_ValueBoolean(int x){ESCX_Value v;v.type=ESCX_VALUE_BOOLEAN;v.boolean_value=x?ESCX_TRUE:ESCX_FALSE;v.number_value=x?1.0:0.0;v.string_value=(const char*)0;v.string_length=0U;return v;}
static ESCX_Value ESCX_ValueNumber(double x){ESCX_Value v;v.type=ESCX_VALUE_NUMBER;v.boolean_value=ESCX_FALSE;v.number_value=x;v.string_value=(const char*)0;v.string_length=0U;return v;}

static ESCX_Value ESCX_ValueStringLiteral(const char* source){ESCX_Value v;ESCX_UINT16_T n;n=0U;if(source==(const char*)0)return ESCX_ValueUndefined();while(source[n]!='\0')++n;v.type=ESCX_VALUE_STRING;v.boolean_value=(n!=0U)?ESCX_TRUE:ESCX_FALSE;v.number_value=ESCX_NumberNaN();v.string_value=source;v.string_length=n;return v;}
static ESCX_Value ESCX_ValueStringCopy(char* destination,ESCX_UINT16_T capacity,const char* source){ESCX_Value v;ESCX_UINT16_T n;n=0U;if(destination==(char*)0||capacity==0U||source==(const char*)0)return ESCX_ValueUndefined();while(source[n]!='\0'&&(ESCX_UINT16_T)(n+1U)<capacity){destination[n]=source[n];++n;}if(source[n]!='\0'){destination[0]='\0';return ESCX_ValueUndefined();}destination[n]='\0';v.type=ESCX_VALUE_STRING;v.boolean_value=(n!=0U)?ESCX_TRUE:ESCX_FALSE;v.number_value=ESCX_NumberNaN();v.string_value=destination;v.string_length=n;return v;}
static ESCX_Value ESCX_ValueStringConcat(char* destination,ESCX_UINT16_T capacity,ESCX_Value a,ESCX_Value b){ESCX_UINT16_T n,i;if(a.type!=ESCX_VALUE_STRING||b.type!=ESCX_VALUE_STRING)return ESCX_ValueUndefined();if(destination==(char*)0||capacity==0U)return ESCX_ValueUndefined();if((unsigned long)a.string_length+(unsigned long)b.string_length>=(unsigned long)capacity){destination[0]='\0';return ESCX_ValueUndefined();}n=0U;for(i=0U;i<a.string_length;++i)destination[n++]=a.string_value[i];for(i=0U;i<b.string_length;++i)destination[n++]=b.string_value[i];destination[n]='\0';return ESCX_ValueStringLiteral(destination);}

static double ESCX_ValueToNumber(ESCX_Value v){if(v.type==ESCX_VALUE_NUMBER)return v.number_value;if(v.type==ESCX_VALUE_BOOLEAN)return v.boolean_value?1.0:0.0;if(v.type==ESCX_VALUE_NULL)return 0.0;return ESCX_NumberNaN();}
static ESCX_BOOL_T ESCX_ValueToBoolean(ESCX_Value v){if(v.type==ESCX_VALUE_UNDEFINED||v.type==ESCX_VALUE_NULL)return ESCX_FALSE;if(v.type==ESCX_VALUE_BOOLEAN)return v.boolean_value;if(v.type==ESCX_VALUE_NUMBER)return((v.number_value!=0.0)&&(v.number_value==v.number_value))?ESCX_TRUE:ESCX_FALSE;if(v.type==ESCX_VALUE_STRING)return v.string_length!=0U?ESCX_TRUE:ESCX_FALSE;return ESCX_FALSE;}
static ESCX_BOOL_T ESCX_ValueStrictEqual(ESCX_Value a,ESCX_Value b){if(a.type!=b.type)return ESCX_FALSE;if(a.type==ESCX_VALUE_UNDEFINED||a.type==ESCX_VALUE_NULL)return ESCX_TRUE;if(a.type==ESCX_VALUE_BOOLEAN)return a.boolean_value==b.boolean_value?ESCX_TRUE:ESCX_FALSE;if(a.type==ESCX_VALUE_STRING)return strcmp(a.string_value,b.string_value)==0?ESCX_TRUE:ESCX_FALSE;return a.number_value==b.number_value?ESCX_TRUE:ESCX_FALSE;}
static ESCX_BOOL_T ESCX_ValueAbstractEqual(ESCX_Value a,ESCX_Value b){if(a.type==b.type)return ESCX_ValueStrictEqual(a,b);if((a.type==ESCX_VALUE_NULL&&b.type==ESCX_VALUE_UNDEFINED)||(a.type==ESCX_VALUE_UNDEFINED&&b.type==ESCX_VALUE_NULL))return ESCX_TRUE;if(a.type==ESCX_VALUE_BOOLEAN||b.type==ESCX_VALUE_BOOLEAN)return ESCX_ValueToNumber(a)==ESCX_ValueToNumber(b)?ESCX_TRUE:ESCX_FALSE;return ESCX_FALSE;}
#endif
