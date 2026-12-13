import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class NumericCoercionC90(unittest.TestCase):
    def test_utf16_number_and_equality(self):
        source = r'''
#include "ESCXValue.h"
static ESCX_Value value(const char *s) {
    static ESCX_UINT16_T data[128];
    unsigned int i=0U;
    while(s[i] && i<127U) {data[i]=(ESCX_UINT16_T)(unsigned char)s[i];++i;}
    data[i]=0U;
    return ESCX_ValueStringView(data,(ESCX_UINT16_T)i);
}
int main(void) {
    double n;
    n=ESCX_ValueToNumber(value(" 42.5 "));
    if(n!=42.5)return 1;
    if(ESCX_ValueToNumber(value(""))!=0.0)return 2;
    if(ESCX_ValueToNumber(value("0x10"))!=16.0)return 3;
    if(ESCX_ValueToNumber(value("1.25e2"))!=125.0)return 4;
    if(ESCX_ValueToNumber(value("invalid"))==ESCX_ValueToNumber(value("invalid")))return 5;
    if(ESCX_ValueAbstractEqual(value("42"),ESCX_ValueNumber(42.0))!=ESCX_TRUE)return 6;
    if(ESCX_ValueToNumber(value("-0"))!=0.0)return 7;
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            src=pathlib.Path(tmp)/'numeric.c'
            exe=pathlib.Path(tmp)/'numeric'
            src.write_text(source)
            subprocess.run(['cc','-std=c89','-pedantic-errors','-I',str(ROOT/'include'),str(src),'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__ == '__main__': unittest.main()
