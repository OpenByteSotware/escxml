#include "StateMachine.hpp"
#include <utility>
#include <algorithm>
namespace escxml {
StateMachine::StateMachine(std::vector<State> states, std::vector<Transition> transitions,
                         std::vector<int> initial)
    : states_(std::move(states)), transitions_(std::move(transitions)),
      initial_(std::move(initial)), active_(states_.size(), false) {
    for (const auto& t : transitions_)
        if (t.source < 0 || static_cast<std::size_t>(t.source) >= states_.size() ||
            t.target < 0 || static_cast<std::size_t>(t.target) >= states_.size()) valid_ = false;
}
bool StateMachine::enter(int index) {
    if (index < 0 || static_cast<std::size_t>(index) >= states_.size()) return false;
    if (active_[static_cast<std::size_t>(index)]) return true;
    active_[static_cast<std::size_t>(index)] = true;
    const auto& s = states_[static_cast<std::size_t>(index)];
    if (s.final_state && s.parent < 0) { finished_ = true; final_ = s.id; }
    for (int child : s.initial) if (!enter(child)) return false;
    return true;
}
bool StateMachine::activeAncestor(int index) const {
    while (index >= 0 && static_cast<std::size_t>(index) < states_.size()) {
        if (active_[static_cast<std::size_t>(index)]) return true;
        index = states_[static_cast<std::size_t>(index)].parent;
    }
    return false;
}
bool StateMachine::transition(const std::string& event) {
    for (const auto& t : transitions_) {
        if (!activeAncestor(t.source) || t.event != event) continue;
        std::fill(active_.begin(), active_.end(), false);
        std::vector<int> path;
        for (int i=t.target; i>=0; i=states_[static_cast<std::size_t>(i)].parent) path.push_back(i);
        for (auto it=path.rbegin();it!=path.rend();++it) {
            if (!enter(*it)) { valid_=false; return false; }
        }
        return true;
    }
    return false;
}
void StateMachine::stabilize() {
    for (std::size_t n=0;n<1024 && !finished_;++n) {
        if (!transition("")) return;
        if (n==1023) exhausted_=true;
    }
}
Status StateMachine::initialize() {
    if (!valid_) return Status::invalid_definition;
    std::fill(active_.begin(),active_.end(),false);
    events_.clear(); final_.clear(); finished_=false; exhausted_=false;
    for (int index : initial_) if (!enter(index)) return Status::invalid_definition;
    stabilize();
    return exhausted_ ? Status::step_limit : Status::processed;
}
Status StateMachine::dispatch(const std::string& event) {
    if (!valid_) return Status::invalid_definition;
    events_.push_back(event); return process();
}
Status StateMachine::process() {
    while (!events_.empty() && !finished_) {
        std::string event=std::move(events_.front()); events_.pop_front();
        transition(event); stabilize();
        if (exhausted_) return Status::step_limit;
    }
    return valid_ ? Status::processed : Status::invalid_definition;
}
bool StateMachine::isActive(const std::string& id) const {
    for (std::size_t i=0;i<states_.size();++i)
        if (states_[i].id==id) return active_[i];
    return false;
}
}
