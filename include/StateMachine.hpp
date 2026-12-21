#ifndef ESCX_CPP_STATE_MACHINE_HPP
#define ESCX_CPP_STATE_MACHINE_HPP
#include <cstddef>
#include <deque>
#include <string>
#include <vector>
namespace escxml {
enum class Status { processed, invalid_definition, step_limit };
struct State { std::string id; int parent; bool final_state; std::vector<int> initial; };
struct Transition { int source; int target; std::string event; };
class StateMachine {
public:
    StateMachine(std::vector<State> states, std::vector<Transition> transitions,
                 std::vector<int> initial);
    Status initialize();
    Status dispatch(const std::string& event);
    Status process();
    bool isActive(const std::string& id) const;
    bool isFinished() const noexcept { return finished_; }
    const std::string& finalState() const noexcept { return final_; }
private:
    bool enter(int index);
    bool transition(const std::string& event);
    bool activeAncestor(int index) const;
    void stabilize();
    std::vector<State> states_;
    std::vector<Transition> transitions_;
    std::vector<int> initial_;
    std::vector<bool> active_;
    std::deque<std::string> events_;
    std::string final_;
    bool finished_ = false;
    bool valid_ = true;
    bool exhausted_ = false;
};
}
#endif
