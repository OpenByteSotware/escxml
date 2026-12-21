#include "cpp_stage3_event_prefix.hpp"
int main() {
 auto machine=generated::make_cpp_stage3_event_prefix();
 if(machine.initialize()!=escxml::Status::processed) return 2;
 if(machine.dispatch("device.ready.extra")!=escxml::Status::processed) return 3;
 return machine.isFinished() && machine.finalState()=="pass" ? 0 : 1;
}
