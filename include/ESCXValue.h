#ifndef ESCX_VALUE_H
#define ESCX_VALUE_H
#include "ESCXNumber.h"
#include "DataTypes.h"
#include <limits.h>
#include <stdio.h>
#include <math.h>
#ifndef ESCX_VALUE_STRING_CAPACITY
#define ESCX_VALUE_STRING_CAPACITY 512U
#endif
typedef enum ESCX_ValueType { ESCX_VALUE_UNDEFINED=0,ESCX_VALUE_NULL=1,ESCX_VALUE_BOOLEAN=2,ESCX_VALUE_NUMBER=3,ESCX_VALUE_STRING=4,ESCX_VALUE_ARRAY=5,ESCX_VALUE_OBJECT=6 } ESCX_ValueType;
typedef struct ESCX_Value { ESCX_BYTE_T type;ESCX_BOOL_T boolean_value;double number_value;const ESCX_UINT16_T* string_value;ESCX_UINT16_T string_length;const struct ESCX_Value* array_elements;ESCX_UINT16_T array_length; } ESCX_Value;
/* Optional client-owned diagnostic sink. No allocation, I/O or global state. */
typedef void (*ESCX_LogCallback)(const char* label, ESCX_Value value, void* user);
static void ESCX_LogEmit(ESCX_LogCallback callback, const char* label, ESCX_Value value, void* user)
{ if(callback!=(ESCX_LogCallback)0) callback(label,value,user); }
static ESCX_Value ESCX_ValueUndefined(void){ESCX_Value v;v.type=ESCX_VALUE_UNDEFINED;v.boolean_value=ESCX_FALSE;v.number_value=0.0;v.string_value=(const ESCX_UINT16_T*)0;v.string_length=0U;v.array_elements=(const ESCX_Value*)0;v.array_length=0U;return v;}
static ESCX_Value ESCX_ValueNull(void){ESCX_Value v;v.type=ESCX_VALUE_NULL;v.boolean_value=ESCX_FALSE;v.number_value=0.0;v.string_value=(const ESCX_UINT16_T*)0;v.string_length=0U;v.array_elements=(const ESCX_Value*)0;v.array_length=0U;return v;}
static ESCX_Value ESCX_ValueBoolean(int x){ESCX_Value v;v.type=ESCX_VALUE_BOOLEAN;v.boolean_value=x?ESCX_TRUE:ESCX_FALSE;v.number_value=x?1.0:0.0;v.string_value=(const ESCX_UINT16_T*)0;v.string_length=0U;v.array_elements=(const ESCX_Value*)0;v.array_length=0U;return v;}
static ESCX_Value ESCX_ValueNumber(double x){ESCX_Value v;v.type=ESCX_VALUE_NUMBER;v.boolean_value=ESCX_FALSE;v.number_value=x;v.string_value=(const ESCX_UINT16_T*)0;v.string_length=0U;v.array_elements=(const ESCX_Value*)0;v.array_length=0U;return v;}
static ESCX_Value ESCX_ValueStringView(const ESCX_UINT16_T* source,ESCX_UINT16_T length){ESCX_Value v;v.type=ESCX_VALUE_STRING;v.boolean_value=length?ESCX_TRUE:ESCX_FALSE;v.number_value=ESCX_NumberNaN();v.string_value=source;v.string_length=length;v.array_elements=(const ESCX_Value*)0;v.array_length=0U;return v;}
static ESCX_BOOL_T ESCX_Utf8Next(const unsigned char** cursor,unsigned long* scalar){const unsigned char* p;unsigned long c,min;ESCX_BYTE_T count,i;p=*cursor;c=*p++;if(c<0x80UL){*scalar=c;*cursor=p;return ESCX_TRUE;}if((c&0xE0UL)==0xC0UL){count=1U;c&=0x1FUL;min=0x80UL;}else if((c&0xF0UL)==0xE0UL){count=2U;c&=0x0FUL;min=0x800UL;}else if((c&0xF8UL)==0xF0UL){count=3U;c&=0x07UL;min=0x10000UL;}else return ESCX_FALSE;for(i=0U;i<count;++i){if((p[i]&0xC0U)!=0x80U)return ESCX_FALSE;c=(c<<6)|(unsigned long)(p[i]&0x3FU);}p+=count;if(c<min||c>0x10FFFFUL||(c>=0xD800UL&&c<=0xDFFFUL))return ESCX_FALSE;*scalar=c;*cursor=p;return ESCX_TRUE;}
static ESCX_Value ESCX_ValueStringCopyUtf8(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,const char* source){const unsigned char* p;unsigned long scalar;ESCX_UINT16_T n;if(destination==(ESCX_UINT16_T*)0||capacity==0U||source==(const char*)0)return ESCX_ValueUndefined();p=(const unsigned char*)source;n=0U;while(*p){if(ESCX_Utf8Next(&p,&scalar)==ESCX_FALSE){destination[0]=0U;return ESCX_ValueUndefined();}if(scalar<=0xFFFFUL){if((ESCX_UINT16_T)(n+1U)>=capacity){destination[0]=0U;return ESCX_ValueUndefined();}destination[n++]=(ESCX_UINT16_T)scalar;}else{if((ESCX_UINT16_T)(n+2U)>=capacity){destination[0]=0U;return ESCX_ValueUndefined();}scalar-=0x10000UL;destination[n++]=(ESCX_UINT16_T)(0xD800UL+(scalar>>10));destination[n++]=(ESCX_UINT16_T)(0xDC00UL+(scalar&0x3FFUL));}}destination[n]=0U;return ESCX_ValueStringView(destination,n);}
static double ESCX_ValueStringLength(ESCX_Value source){return(source.type==ESCX_VALUE_STRING)?(double)source.string_length:ESCX_NumberNaN();}
static ESCX_Value ESCX_ValueStringAt(ESCX_Value source,double index){ESCX_UINT16_T position;if(source.type!=ESCX_VALUE_STRING||index!=index||index<0.0||index>65535.0)return ESCX_ValueUndefined();position=(ESCX_UINT16_T)index;if((double)position!=index||position>=source.string_length)return ESCX_ValueUndefined();return ESCX_ValueStringView(&source.string_value[position],1U);}
static double ESCX_ValueToInteger(double value){long integer;if(value!=value||value==0.0)return 0.0;if(value>(double)LONG_MAX||value<(double)LONG_MIN)return value;integer=(long)value;return(double)integer;}
static ESCX_Value ESCX_ValueStringCharAt(ESCX_Value source,double index){double integer;if(source.type!=ESCX_VALUE_STRING)return ESCX_ValueUndefined();integer=ESCX_ValueToInteger(index);if(integer<0.0||integer>65535.0||(ESCX_UINT16_T)integer>=source.string_length)return ESCX_ValueStringView(source.string_value,0U);return ESCX_ValueStringView(&source.string_value[(ESCX_UINT16_T)integer],1U);}
static double ESCX_ValueStringCharCodeAt(ESCX_Value source,double index){ESCX_Value value;value=ESCX_ValueStringCharAt(source,index);return(value.type==ESCX_VALUE_STRING&&value.string_length==1U)?(double)value.string_value[0]:ESCX_NumberNaN();}
static ESCX_UINT16_T ESCX_NumberToUint16(double code){long integer;unsigned long magnitude;if(code!=code||code==0.0||code>(double)LONG_MAX||code<(double)LONG_MIN)return 0U;integer=(long)code;if(integer>=0L)return(ESCX_UINT16_T)((unsigned long)integer&0xFFFFUL);magnitude=(unsigned long)(-(integer+1L))+1UL;return(ESCX_UINT16_T)((0x10000UL-(magnitude&0xFFFFUL))&0xFFFFUL);}
static ESCX_Value ESCX_ValueStringFromCharCode(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,double code){if(destination==(ESCX_UINT16_T*)0||capacity<2U)return ESCX_ValueUndefined();destination[0]=ESCX_NumberToUint16(code);destination[1]=0U;return ESCX_ValueStringView(destination,1U);}
static double ESCX_ValueClampInteger(double value,double minimum,double maximum){double integer;integer=ESCX_ValueToInteger(value);if(integer<minimum)return minimum;if(integer>maximum)return maximum;return integer;}
static ESCX_Value ESCX_ValueStringRange(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,double start,double end){ESCX_UINT16_T first,last,length,i;if(source.type!=ESCX_VALUE_STRING||destination==(ESCX_UINT16_T*)0||capacity==0U)return ESCX_ValueUndefined();first=(ESCX_UINT16_T)ESCX_ValueClampInteger(start,0.0,(double)source.string_length);last=(ESCX_UINT16_T)ESCX_ValueClampInteger(end,0.0,(double)source.string_length);if(last<first){i=first;first=last;last=i;}length=(ESCX_UINT16_T)(last-first);if(length>=capacity)return ESCX_ValueUndefined();for(i=0U;i<length;++i)destination[i]=source.string_value[first+i];destination[length]=0U;return ESCX_ValueStringView(destination,length);}
static ESCX_Value ESCX_ValueStringSubstring(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,double start,double end,ESCX_BOOL_T has_end){double finish;finish=(has_end!=ESCX_FALSE)?end:(double)source.string_length;return ESCX_ValueStringRange(destination,capacity,source,start,finish);}
static ESCX_Value ESCX_ValueStringSlice(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,double start,double end,ESCX_BOOL_T has_end){double length,first,last;ESCX_UINT16_T count,i;length=(double)source.string_length;first=ESCX_ValueToInteger(start);last=(has_end!=ESCX_FALSE)?ESCX_ValueToInteger(end):length;if(first<0.0)first=length+first;if(last<0.0)last=length+last;first=ESCX_ValueClampInteger(first,0.0,length);last=ESCX_ValueClampInteger(last,0.0,length);if(last<first)last=first;count=(ESCX_UINT16_T)(last-first);if(source.type!=ESCX_VALUE_STRING||destination==(ESCX_UINT16_T*)0||count>=capacity)return ESCX_ValueUndefined();for(i=0U;i<count;++i)destination[i]=source.string_value[(ESCX_UINT16_T)first+i];destination[count]=0U;return ESCX_ValueStringView(destination,count);}
static ESCX_Value ESCX_ValueStringSubstr(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,double start,double count_value,ESCX_BOOL_T has_count){double length,first,count;length=(double)source.string_length;first=ESCX_ValueToInteger(start);if(first<0.0)first=length+first;first=ESCX_ValueClampInteger(first,0.0,length);count=(has_count!=ESCX_FALSE)?ESCX_ValueToInteger(count_value):(length-first);if(count<0.0)count=0.0;if(count>length-first)count=length-first;return ESCX_ValueStringSlice(destination,capacity,source,first,first+count,ESCX_TRUE);}
static ESCX_BOOL_T ESCX_ValueStringMatchAt(ESCX_Value source,ESCX_Value search,ESCX_UINT16_T position){ESCX_UINT16_T i;if(source.type!=ESCX_VALUE_STRING||search.type!=ESCX_VALUE_STRING)return ESCX_FALSE;if((unsigned long)position+(unsigned long)search.string_length>(unsigned long)source.string_length)return ESCX_FALSE;for(i=0U;i<search.string_length;++i)if(source.string_value[position+i]!=search.string_value[i])return ESCX_FALSE;return ESCX_TRUE;}
static double ESCX_ValueStringIndexOf(ESCX_Value source,ESCX_Value search,double position){ESCX_UINT16_T start,i;if(source.type!=ESCX_VALUE_STRING||search.type!=ESCX_VALUE_STRING)return -1.0;start=(ESCX_UINT16_T)ESCX_ValueClampInteger(position,0.0,(double)source.string_length);if(search.string_length==0U)return(double)start;if(search.string_length>source.string_length)return -1.0;for(i=start;i<=(ESCX_UINT16_T)(source.string_length-search.string_length);++i)if(ESCX_ValueStringMatchAt(source,search,i)!=ESCX_FALSE)return(double)i;return -1.0;}
static double ESCX_ValueStringLastIndexOf(ESCX_Value source,ESCX_Value search,double position,ESCX_BOOL_T has_position){long i;double limit;if(source.type!=ESCX_VALUE_STRING||search.type!=ESCX_VALUE_STRING)return -1.0;limit=(has_position!=ESCX_FALSE)?ESCX_ValueClampInteger(position,0.0,(double)source.string_length):(double)source.string_length;if(search.string_length==0U)return limit;if(search.string_length>source.string_length)return -1.0;if(limit>(double)(source.string_length-search.string_length))limit=(double)(source.string_length-search.string_length);i=(long)limit;for(;i>=0L;--i)if(ESCX_ValueStringMatchAt(source,search,(ESCX_UINT16_T)i)!=ESCX_FALSE)return(double)i;return -1.0;}
static ESCX_BOOL_T ESCX_ValueStringIncludes(ESCX_Value source,ESCX_Value search,double position){return ESCX_ValueStringIndexOf(source,search,position)>=0.0?ESCX_TRUE:ESCX_FALSE;}
static ESCX_BOOL_T ESCX_ValueStringStartsWith(ESCX_Value source,ESCX_Value search,double position){double start;start=ESCX_ValueClampInteger(position,0.0,(double)source.string_length);return ESCX_ValueStringMatchAt(source,search,(ESCX_UINT16_T)start);}
static ESCX_BOOL_T ESCX_ValueStringEndsWith(ESCX_Value source,ESCX_Value search,double end_position,ESCX_BOOL_T has_end){double end;if(source.type!=ESCX_VALUE_STRING||search.type!=ESCX_VALUE_STRING)return ESCX_FALSE;end=(has_end!=ESCX_FALSE)?ESCX_ValueClampInteger(end_position,0.0,(double)source.string_length):(double)source.string_length;if((double)search.string_length>end)return ESCX_FALSE;return ESCX_ValueStringMatchAt(source,search,(ESCX_UINT16_T)(end-(double)search.string_length));}
static ESCX_BOOL_T ESCX_ValueStringAppend(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_UINT16_T* length,ESCX_Value value){ESCX_UINT16_T i;if(value.type!=ESCX_VALUE_STRING||(unsigned long)(*length)+(unsigned long)value.string_length>=(unsigned long)capacity)return ESCX_FALSE;for(i=0U;i<value.string_length;++i)destination[(*length)++]=value.string_value[i];return ESCX_TRUE;}
static ESCX_BOOL_T ESCX_ValueStringAppendUnit(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_UINT16_T* length,ESCX_UINT16_T value){if((ESCX_UINT16_T)(*length+1U)>=capacity)return ESCX_FALSE;destination[(*length)++]=value;return ESCX_TRUE;}
static ESCX_Value ESCX_ValueStringReplace(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,ESCX_Value search,ESCX_Value replacement,ESCX_BOOL_T replace_all){ESCX_UINT16_T i,out;if(source.type!=ESCX_VALUE_STRING||search.type!=ESCX_VALUE_STRING||replacement.type!=ESCX_VALUE_STRING||destination==(ESCX_UINT16_T*)0||capacity==0U)return ESCX_ValueUndefined();i=0U;out=0U;if(search.string_length==0U){if(ESCX_ValueStringAppend(destination,capacity,&out,replacement)==ESCX_FALSE)return ESCX_ValueUndefined();while(i<source.string_length){if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();if(replace_all!=ESCX_FALSE&&ESCX_ValueStringAppend(destination,capacity,&out,replacement)==ESCX_FALSE)return ESCX_ValueUndefined();}destination[out]=0U;return ESCX_ValueStringView(destination,out);}while(i<source.string_length){if(ESCX_ValueStringMatchAt(source,search,i)!=ESCX_FALSE){if(ESCX_ValueStringAppend(destination,capacity,&out,replacement)==ESCX_FALSE)return ESCX_ValueUndefined();i=(ESCX_UINT16_T)(i+search.string_length);if(replace_all==ESCX_FALSE){while(i<source.string_length)if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();break;}}else{if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();}}destination[out]=0U;return ESCX_ValueStringView(destination,out);}
typedef struct ESCX_Regex { ESCX_Value pattern; ESCX_BOOL_T global; ESCX_BOOL_T ignore_case; ESCX_BOOL_T anchored_start; ESCX_BOOL_T anchored_end; } ESCX_Regex;
static ESCX_UINT16_T ESCX_RegexFold(ESCX_UINT16_T value,ESCX_BOOL_T ignore_case){if(ignore_case!=ESCX_FALSE&&value>=0x0041U&&value<=0x005AU)return(ESCX_UINT16_T)(value+0x20U);return value;}
static ESCX_BOOL_T ESCX_RegexMatchAt(ESCX_Value source,const ESCX_Regex* regex,ESCX_UINT16_T position,ESCX_UINT16_T* length){ESCX_UINT16_T i,start,end,unit;if(regex==(const ESCX_Regex*)0||regex->pattern.type!=ESCX_VALUE_STRING||source.type!=ESCX_VALUE_STRING)return ESCX_FALSE;start=regex->anchored_start?1U:0U;end=regex->pattern.string_length-(regex->anchored_end?1U:0U);if(regex->anchored_start!=ESCX_FALSE&&position!=0U)return ESCX_FALSE;if((unsigned long)position+(unsigned long)(end-start)>(unsigned long)source.string_length)return ESCX_FALSE;if(regex->anchored_end!=ESCX_FALSE&&(ESCX_UINT16_T)(position+end-start)!=source.string_length)return ESCX_FALSE;for(i=start;i<end;++i){unit=regex->pattern.string_value[i];if(unit==0x002EU)continue;if(unit==0x005CU&&i+1U<end){unit=regex->pattern.string_value[++i];}if(ESCX_RegexFold(unit,regex->ignore_case)!=ESCX_RegexFold(source.string_value[position+(i-start)],regex->ignore_case))return ESCX_FALSE;}*length=(ESCX_UINT16_T)(end-start);return ESCX_TRUE;}
static ESCX_BOOL_T ESCX_RegexAppendReplacement(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_UINT16_T* output,ESCX_Value replacement,ESCX_Value source,ESCX_UINT16_T position,ESCX_UINT16_T length){ESCX_UINT16_T i;for(i=0U;i<replacement.string_length;++i){if(replacement.string_value[i]==0x0024U&&i+1U<replacement.string_length&&replacement.string_value[i+1U]==0x0026U){ESCX_Value match;match=ESCX_ValueStringView(&source.string_value[position],length);if(ESCX_ValueStringAppend(destination,capacity,output,match)==ESCX_FALSE)return ESCX_FALSE;++i;}else if(ESCX_ValueStringAppendUnit(destination,capacity,output,replacement.string_value[i])==ESCX_FALSE)return ESCX_FALSE;}return ESCX_TRUE;}
static ESCX_Value ESCX_ValueRegexReplace(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source,const ESCX_Regex* regex,ESCX_Value replacement){ESCX_UINT16_T i,out,length;if(destination==(ESCX_UINT16_T*)0||regex==(const ESCX_Regex*)0||replacement.type!=ESCX_VALUE_STRING)return ESCX_ValueUndefined();i=0U;out=0U;while(i<=source.string_length){length=0U;if(ESCX_RegexMatchAt(source,regex,i,&length)!=ESCX_FALSE){if(ESCX_RegexAppendReplacement(destination,capacity,&out,replacement,source,i,length)==ESCX_FALSE)return ESCX_ValueUndefined();i=(ESCX_UINT16_T)(i+length);if(regex->global==ESCX_FALSE){while(i<source.string_length)if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();break;}if(length==0U&&i<source.string_length){if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();}}else{if(i==source.string_length)break;if(ESCX_ValueStringAppendUnit(destination,capacity,&out,source.string_value[i++])==ESCX_FALSE)return ESCX_ValueUndefined();}}destination[out]=0U;return ESCX_ValueStringView(destination,out);}
static ESCX_Value ESCX_ValueStringCopy(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source){ESCX_UINT16_T i;if(source.type!=ESCX_VALUE_STRING||destination==(ESCX_UINT16_T*)0||capacity==0U||source.string_length>=capacity)return ESCX_ValueUndefined();for(i=0U;i<source.string_length;++i)destination[i]=source.string_value[i];destination[source.string_length]=0U;return ESCX_ValueStringView(destination,source.string_length);}
static ESCX_Value ESCX_ValueAssign(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value source){if(source.type==ESCX_VALUE_STRING)return ESCX_ValueStringCopy(destination,capacity,source);return source;}
static ESCX_Value ESCX_ValueStringConcat(ESCX_UINT16_T* destination,ESCX_UINT16_T capacity,ESCX_Value a,ESCX_Value b){ESCX_UINT16_T i,n;if(a.type!=ESCX_VALUE_STRING||b.type!=ESCX_VALUE_STRING||destination==(ESCX_UINT16_T*)0||(unsigned long)a.string_length+(unsigned long)b.string_length>=(unsigned long)capacity)return ESCX_ValueUndefined();n=0U;for(i=0U;i<a.string_length;++i)destination[n++]=a.string_value[i];for(i=0U;i<b.string_length;++i)destination[n++]=b.string_value[i];destination[n]=0U;return ESCX_ValueStringView(destination,n);}
static ESCX_Value ESCX_ValueObject(void){ESCX_Value v=ESCX_ValueUndefined();v.type=ESCX_VALUE_OBJECT;return v;}
static ESCX_Value ESCX_ValueArrayView(const ESCX_Value* elements,ESCX_UINT16_T length){ESCX_Value v=ESCX_ValueUndefined();v.type=ESCX_VALUE_ARRAY;v.array_elements=elements;v.array_length=length;return v;}
/* Non-owning, bounded views. Caller retains all backing storage through event dispatch. */
typedef struct ESCX_ObjectEntry { const ESCX_UINT16_T* key; ESCX_UINT16_T key_length; ESCX_Value value; } ESCX_ObjectEntry;
static ESCX_Value ESCX_ValueObjectView(const ESCX_ObjectEntry* entries,ESCX_UINT16_T length){ESCX_Value v=ESCX_ValueObject();v.array_elements=(const ESCX_Value*)entries;v.array_length=length;return v;}
static ESCX_Value ESCX_ValueArrayAt(ESCX_Value v,double index){ESCX_UINT16_T i;if(v.type!=ESCX_VALUE_ARRAY||v.array_elements==(const ESCX_Value*)0||index<0.0||index>=(double)v.array_length)return ESCX_ValueUndefined();i=(ESCX_UINT16_T)index;if((double)i!=index)return ESCX_ValueUndefined();return v.array_elements[i];}
static ESCX_Value ESCX_ValueObjectGet(ESCX_Value v,const ESCX_UINT16_T* key,ESCX_UINT16_T length){const ESCX_ObjectEntry* entries;ESCX_UINT16_T i,j;if(v.type!=ESCX_VALUE_OBJECT||v.array_elements==(const ESCX_Value*)0||key==(const ESCX_UINT16_T*)0)return ESCX_ValueUndefined();entries=(const ESCX_ObjectEntry*)v.array_elements;for(i=0U;i<v.array_length;++i){if(entries[i].key_length!=length||entries[i].key==(const ESCX_UINT16_T*)0)continue;for(j=0U;j<length;++j)if(entries[i].key[j]!=key[j])break;if(j==length)return entries[i].value;}return ESCX_ValueUndefined();}
/* Bounded ECMAScript-style string conversion; depth guard prevents cyclic views. */
static ESCX_BOOL_T ESCX_ValueAppendCoerced(ESCX_UINT16_T* dst,ESCX_UINT16_T cap,ESCX_UINT16_T* length,ESCX_Value v,ESCX_BYTE_T depth){
    const char* ascii;char number[128];ESCX_UINT16_T i;ESCX_UINT16_T n;ESCX_Value item;
    if(dst==(ESCX_UINT16_T*)0||length==(ESCX_UINT16_T*)0||cap==0U||*length>=cap)return ESCX_FALSE;
    if(v.type==ESCX_VALUE_ARRAY){
        if(depth>=8U|| (v.array_length!=0U&&v.array_elements==(const ESCX_Value*)0))return ESCX_FALSE;
        for(i=0U;i<v.array_length;++i){
            if(i!=0U){if(*length>=cap-1U)return ESCX_FALSE;dst[(*length)++]=44U;dst[*length]=0U;}
            item=v.array_elements[i];
            if(item.type!=ESCX_VALUE_UNDEFINED&&item.type!=ESCX_VALUE_NULL){
                if(!ESCX_ValueAppendCoerced(dst,cap,length,item,(ESCX_BYTE_T)(depth+1U)))return ESCX_FALSE;
            }
        }
        return ESCX_TRUE;
    }
    if(v.type==ESCX_VALUE_STRING){
        if(v.string_length!=0U&&v.string_value==(const ESCX_UINT16_T*)0)return ESCX_FALSE;
        if((unsigned long)*length+(unsigned long)v.string_length>=(unsigned long)cap)return ESCX_FALSE;
        for(i=0U;i<v.string_length;++i)dst[(*length)++]=v.string_value[i];dst[*length]=0U;return ESCX_TRUE;
    }
    if(v.type==ESCX_VALUE_UNDEFINED)ascii="undefined";
    else if(v.type==ESCX_VALUE_NULL)ascii="null";
    else if(v.type==ESCX_VALUE_BOOLEAN)ascii=v.boolean_value?"true":"false";
    else if(v.type==ESCX_VALUE_OBJECT)ascii="[object Object]";
    else if(v.type==ESCX_VALUE_NUMBER){
        if(v.number_value!=v.number_value)ascii="NaN";
        else if(v.number_value>1.0e308)ascii="Infinity";
        else if(v.number_value< -1.0e308)ascii="-Infinity";
        else {sprintf(number,"%.15g",v.number_value==0.0?0.0:v.number_value);ascii=number;}
    }else return ESCX_FALSE;
    n=0U;while(ascii[n]!='\0'){if(*length>=cap-1U)return ESCX_FALSE;dst[(*length)++]=(ESCX_UINT16_T)(unsigned char)ascii[n++];}
    dst[*length]=0U;return ESCX_TRUE;
}
static ESCX_BOOL_T ESCX_ValueStringEqual(ESCX_Value a,ESCX_Value b){ESCX_UINT16_T i;if(a.type!=ESCX_VALUE_STRING||b.type!=ESCX_VALUE_STRING||a.string_length!=b.string_length)return ESCX_FALSE;for(i=0U;i<a.string_length;++i)if(a.string_value[i]!=b.string_value[i])return ESCX_FALSE;return ESCX_TRUE;}
/* Bounded UTF-16 ECMAScript numeric coercion, without allocation or locale dependence. */
static ESCX_BOOL_T ESCX_ValueNumberSpace(ESCX_UINT16_T c)
{
    return (c==9U||c==10U||c==11U||c==12U||c==13U||c==32U||
            c==160U||c==0x1680U||c==0x2028U||c==0x2029U||
            c==0x202FU||c==0x205FU||c==0x3000U||
            (c>=0x2000U&&c<=0x200AU)||c==0xFEFFU)?ESCX_TRUE:ESCX_FALSE;
}
static double ESCX_ValueStringNumber(ESCX_Value v)
{
    ESCX_UINT16_T i,end,begin,c;
    ESCX_BOOL_T negative,seen_digit;
    double value,scale,exponent;
    int exp_sign,exp_value,base,digit;
    begin=0U;
    end=v.string_length;
    if(v.string_value==(const ESCX_UINT16_T*)0)return ESCX_NumberNaN();
    while(begin<end&&ESCX_ValueNumberSpace(v.string_value[begin]))++begin;
    while(end>begin&&ESCX_ValueNumberSpace(v.string_value[end-1U]))--end;
    if(begin==end)return 0.0;
    i=begin;
    negative=ESCX_FALSE;
    if(v.string_value[i]==43U||v.string_value[i]==45U){negative=(v.string_value[i]==45U)?ESCX_TRUE:ESCX_FALSE;++i;}
    if(end-i==8U&&v.string_value[i]==73U&&v.string_value[i+1U]==110U&&
       v.string_value[i+2U]==102U&&v.string_value[i+3U]==105U&&
       v.string_value[i+4U]==110U&&v.string_value[i+5U]==105U&&
       v.string_value[i+6U]==116U&&v.string_value[i+7U]==121U)
        return negative?-HUGE_VAL:HUGE_VAL;
    if(i==end)return ESCX_NumberNaN();
    if(i==begin&&end-i>2U&&v.string_value[i]==48U){
        c=v.string_value[i+1U];
        base=(c==120U||c==88U)?16:((c==98U||c==66U)?2:((c==111U||c==79U)?8:0));
        if(base!=0){
            value=0.0;
            for(i=(ESCX_UINT16_T)(i+2U);i<end;++i){
                c=v.string_value[i];
                digit=(c>=48U&&c<=57U)?(int)(c-48U):
                      ((c>=65U&&c<=70U)?(int)(c-65U+10U):
                      ((c>=97U&&c<=102U)?(int)(c-97U+10U):-1));
                if(digit<0||digit>=base)return ESCX_NumberNaN();
                value=value*(double)base+(double)digit;
            }
            return value;
        }
    }
    value=0.0;scale=1.0;seen_digit=ESCX_FALSE;
    while(i<end&&v.string_value[i]>=48U&&v.string_value[i]<=57U){
        seen_digit=ESCX_TRUE;value=value*10.0+(double)(v.string_value[i]-48U);++i;
    }
    if(i<end&&v.string_value[i]==46U){
        ++i;
        while(i<end&&v.string_value[i]>=48U&&v.string_value[i]<=57U){
            seen_digit=ESCX_TRUE;scale*=0.1;value+=(double)(v.string_value[i]-48U)*scale;++i;
        }
    }
    if(!seen_digit)return ESCX_NumberNaN();
    if(i<end&&(v.string_value[i]==101U||v.string_value[i]==69U)){
        ++i;exp_sign=1;exp_value=0;
        if(i<end&&(v.string_value[i]==43U||v.string_value[i]==45U)){
            if(v.string_value[i]==45U)exp_sign=-1;
            ++i;
        }
        if(i==end||v.string_value[i]<48U||v.string_value[i]>57U)return ESCX_NumberNaN();
        while(i<end&&v.string_value[i]>=48U&&v.string_value[i]<=57U){
            if(exp_value<10000)exp_value=exp_value*10+(int)(v.string_value[i]-48U);
            ++i;
        }
        exponent=pow(10.0,(double)(exp_sign*exp_value));
        value*=exponent;
    }
    if(i!=end)return ESCX_NumberNaN();
    return negative?-value:value;
}
static double ESCX_ValueToNumber(ESCX_Value v)
{
    if(v.type==ESCX_VALUE_NUMBER)return v.number_value;
    if(v.type==ESCX_VALUE_BOOLEAN)return v.boolean_value?1.0:0.0;
    if(v.type==ESCX_VALUE_NULL)return 0.0;
    if(v.type==ESCX_VALUE_STRING)return ESCX_ValueStringNumber(v);
    return ESCX_NumberNaN();
}
static ESCX_BOOL_T ESCX_ValueToBoolean(ESCX_Value v){if(v.type==ESCX_VALUE_UNDEFINED||v.type==ESCX_VALUE_NULL)return ESCX_FALSE;if(v.type==ESCX_VALUE_BOOLEAN)return v.boolean_value;if(v.type==ESCX_VALUE_NUMBER)return((v.number_value!=0.0)&&(v.number_value==v.number_value))?ESCX_TRUE:ESCX_FALSE;if(v.type==ESCX_VALUE_STRING)return v.string_length?ESCX_TRUE:ESCX_FALSE;return ESCX_FALSE;}
static ESCX_BOOL_T ESCX_ValueStrictEqual(ESCX_Value a,ESCX_Value b){if(a.type!=b.type)return ESCX_FALSE;if(a.type==ESCX_VALUE_UNDEFINED||a.type==ESCX_VALUE_NULL)return ESCX_TRUE;if(a.type==ESCX_VALUE_BOOLEAN)return a.boolean_value==b.boolean_value?ESCX_TRUE:ESCX_FALSE;if(a.type==ESCX_VALUE_STRING)return ESCX_ValueStringEqual(a,b);return a.number_value==b.number_value?ESCX_TRUE:ESCX_FALSE;}
static ESCX_BOOL_T ESCX_ValueAbstractEqual(ESCX_Value a,ESCX_Value b){if(a.type==b.type)return ESCX_ValueStrictEqual(a,b);if((a.type==ESCX_VALUE_NULL&&b.type==ESCX_VALUE_UNDEFINED)||(a.type==ESCX_VALUE_UNDEFINED&&b.type==ESCX_VALUE_NULL))return ESCX_TRUE;if(a.type==ESCX_VALUE_BOOLEAN||b.type==ESCX_VALUE_BOOLEAN)return ESCX_ValueToNumber(a)==ESCX_ValueToNumber(b)?ESCX_TRUE:ESCX_FALSE;if((a.type==ESCX_VALUE_STRING&&b.type==ESCX_VALUE_NUMBER)||(a.type==ESCX_VALUE_NUMBER&&b.type==ESCX_VALUE_STRING))return ESCX_ValueToNumber(a)==ESCX_ValueToNumber(b)?ESCX_TRUE:ESCX_FALSE;return ESCX_FALSE;}
#endif
