#include "StateMachine.hpp"
#include <stdexcept>
int main() {
 escxml::StateMachine m({}, {}, {});
 m.setArray("a", {escxml::Value::numberValue(1)});
 m.arraySet("a",3,escxml::Value::numberValue(9));
 if(m.arrayLength("a")!=4 || m.arrayAt("a",1).type!=escxml::Value::Type::undefined) return 1;
 if(m.arrayAt("a",3).number!=9) return 2;
 m.arraySet("a",15,escxml::Value::numberValue(5));
 if(m.arrayLength("a")!=16) return 3;
 try {m.arraySet("a",16,escxml::Value::numberValue(6)); return 4;} catch(const std::out_of_range&) {}
 return 0;
}
