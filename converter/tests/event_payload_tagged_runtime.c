#include "ESCXValue.h"
int main(void) {
 ESCX_Value values[2]; ESCX_Value array; ESCX_Value object; ESCX_ObjectEntry entries[1];
 ESCX_UINT16_T key[2];
 values[0]=ESCX_ValueNumber(42.0); values[1]=ESCX_ValueBoolean(1);
 array=ESCX_ValueArrayView(values,2U);
 if(ESCX_ValueArrayAt(array,0.0).number_value!=42.0)return 1;
 if(ESCX_ValueArrayAt(array,2.0).type!=ESCX_VALUE_UNDEFINED)return 2;
 if(ESCX_ValueArrayAt(array,0.5).type!=ESCX_VALUE_UNDEFINED)return 3;
 key[0]=0x0069U;key[1]=0x0064U;
 entries[0].key=key;entries[0].key_length=2U;entries[0].value=array;
 object=ESCX_ValueObjectView(entries,1U);
 if(ESCX_ValueObjectGet(object,key,2U).type!=ESCX_VALUE_ARRAY)return 4;
 if(ESCX_ValueObjectGet(object,key,1U).type!=ESCX_VALUE_UNDEFINED)return 5;
 return 0;
}
