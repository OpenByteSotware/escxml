#include "StateMachine.hpp"
#include <cassert>
#include <string>
#include <vector>
int main() {
    std::string log;
    std::vector<escxml::State> states = {
        {"root",-1,false,{1},escxml::Kind::compound},
        {"first",0,false,{},escxml::Kind::atomic,[&](escxml::StateMachine& m){log+="enter1;";m.raise("internal");},[&](escxml::StateMachine&){log+="exit1;";}},
        {"second",0,false,{},escxml::Kind::atomic,[&](escxml::StateMachine&){log+="enter2;";}},
        {"pass",-1,true,{},escxml::Kind::final_state}
    };
    std::vector<escxml::Transition> transitions = {{1,2,"internal",[&](escxml::StateMachine&){log+="transition;";}},{2,3,"finish"}};
    escxml::StateMachine m(states,transitions,{0});
    assert(m.initialize()==escxml::Status::processed);
    assert(m.isActive("second"));
    assert(log=="enter1;exit1;transition;enter2;");
    assert(m.dispatch("finish")==escxml::Status::processed);
    assert(m.isFinished() && m.finalState()=="pass");
}
