#ifndef ESCX_CPP_STATE_MACHINE_HPP
#define ESCX_CPP_STATE_MACHINE_HPP
#include <cstddef>
#include <climits>
#include <chrono>
#include <deque>
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <map>
#include <vector>
namespace escxml {
enum class Status { processed, invalid_definition, step_limit };
enum class Kind { atomic, compound, parallel, final_state, shallow_history, deep_history };
class StateMachine;
struct Value {
    enum class Type { undefined, null_value, boolean, number, string, object };
    Type type = Type::undefined;
    bool boolean = false;
    double number = 0.0;
    std::string text;
    std::u16string utf16;
    std::map<std::string, Value> properties;
    static Value undefinedValue() { return {}; }
    static Value nullValue() { Value v; v.type=Type::null_value; return v; }
    static Value booleanValue(bool x) { Value v; v.type=Type::boolean; v.boolean=x; return v; }
    static Value numberValue(double x) { Value v; v.type=Type::number; v.number=x; return v; }
    static Value stringValue(const std::string& x);
    static Value codeUnitValue(char16_t unit);
    bool strictEquals(const Value& other) const;
    bool abstractEquals(const Value& other) const;
    bool relationalCompare(const Value& other, const std::string& op) const;
    bool truthy() const;
};
using Action = std::function<void(StateMachine&)>;
struct State {
    std::string id;
    int parent = -1;
    bool final_state = false;
    std::vector<int> initial;
    Kind kind = Kind::atomic;
    Action onentry;
    Action onexit;
    std::function<Value(const StateMachine&)> done_data;
    Action data_init;
    Action initial_action;
};
struct Transition {
    int source = -1;
    int target = -1;
    std::string event;
    Action action;
    bool internal = false;
    std::function<bool(const StateMachine&)> guard;
};
struct EventMetadata {
    std::string sendid;
    std::string origin;
    std::string origintype;
    std::string invokeid;
};
class StateMachine {
public:
    using ExternalFunction = std::function<Value(const std::string&, const std::vector<Value>&)>;
    void setExternalFunction(ExternalFunction callback);
    Value callExternal(const std::string& name, const std::vector<Value>& args) const;
    StateMachine(std::vector<State> states, std::vector<Transition> transitions,
                 std::vector<int> initial);
    void markInitializationError() { initialization_error_=true; }
    Status initialize();
    Status dispatch(const std::string& event);
    Status process();
    void addInvocation(int owner, const std::string& id, std::function<StateMachine(const StateMachine&)> factory, bool autoforward, const std::string& idlocation = {}, std::function<void(StateMachine&, const Value&)> finalize = {});
    Value finalData() const { return final_data_; }
    bool hasPendingTimers() const noexcept;
    std::chrono::milliseconds timeUntilNextTimer() const;
    void raise(const std::string& event);
    Value currentEventData() const;
    Value currentEventDataAt(std::size_t index) const;
    const std::string& sessionId() const noexcept { return session_id_; }
    const std::string& machineName() const noexcept { return machine_name_; }
    void setMachineName(const std::string& name) { machine_name_=name; }
    Value currentEventInvokeId() const;
    Value currentEventMetadataValue(const std::string& field) const;
    const std::string& currentEventType() const noexcept { return current_event_type_; }
    void send(const std::string& event, std::chrono::milliseconds delay, const std::string& sendid = {});
    void sendToCurrentEventOrigin(const std::string& event);
    void sendToInvokedChild(const std::string& id, const std::string& event);
    void sendToParent(const std::string& event, std::chrono::milliseconds delay);
    void sendValueToParent(const std::string& event, const Value& payload);
    Value serializeCurrentEvent(const std::string& fields, const std::string& separator) const;
    Status dispatchWithMetadata(const std::string& event, const Value& payload, const EventMetadata& meta);
    void sendPayload(const std::string& event, const Value& payload);
    void sendPayloadDelayed(const std::string& event, const Value& payload, std::chrono::milliseconds delay);
    Value currentEventDataProperty(const std::string& key) const;
    void sendArray(const std::string& event, const std::vector<Value>& data);
    void cancel(const std::string& sendid);
    void setArray(const std::string& name, const std::vector<Value>& elements);
    Value arrayAt(const std::string& name, std::size_t index) const;
    void arraySet(const std::string& name, std::size_t index, const Value& value);
    bool hasArray(const std::string& name) const;
    std::size_t arrayLength(const std::string& name) const;
    std::size_t stringLength(const std::string& name) const;
    Value stringEvaluate(const Value& source, const std::string& method, const std::vector<Value>& arguments) const;
    Value stringIndex(const Value& source, const Value& index) const;
    Value stringAt(const std::string& name, long index) const;
    Value stringCharAt(const std::string& name, long index) const;
    Value stringCharCodeAt(const std::string& name, long index) const;
    static Value stringFromCharCode(long code);
    Value stringOperation(const std::string& name, const std::string& operation, const Value& argument, long first = 0, long second = LONG_MAX) const;
    Value stringRegexReplace(const std::string& name, const std::string& pattern, const std::string& flags, const Value& replacement) const;
    Value stringTransform(const std::string& name, const std::string& operation, const Value& search = Value::undefinedValue(), const Value& replacement = Value::undefinedValue()) const;
    void arrayCopy(const std::string& destination, const std::string& source);
    void arraySlice(const std::string& destination, const std::string& source, long start, long end = LONG_MAX);
    void arrayConcat(const std::string& destination, const std::string& left, const std::string& right);
    void arrayReverse(const std::string& name);
    void arraySortNumeric(const std::string& name);
    void arraySplice(const std::string& destination, const std::string& source, long start, long count, const std::vector<Value>& inserted);
    Value arrayAtExpression(const std::string& name, const Value& index) const;
    Value arrayAtDynamic(const std::string& name, const std::string& indexVariable) const;
    void arraySetDynamic(const std::string& name, const std::string& indexVariable, const Value& value);
    void arrayFill(const std::string& name, const Value& value, long start = 0, long end = LONG_MAX);
    void arrayCopyWithin(const std::string& name, long target, long start, long end = LONG_MAX);
    std::size_t arrayPush(const std::string& name, const Value& value);
    Value arrayPop(const std::string& name);
    std::size_t arrayUnshift(const std::string& name, const Value& value);
    Value arrayShift(const std::string& name);
    long arrayIndexOf(const std::string& name, const Value& value, long from = 0) const;
    long arrayLastIndexOf(const std::string& name, const Value& value, long from = LONG_MAX) const;
    bool arrayIncludes(const std::string& name, const Value& value, long from = 0) const;
    double requireNumber(const Value& value) const;
    double toNumber(const Value& value) const;
    Value ecmaMath(const std::string& function, const std::vector<Value>& arguments) const;
    Value numericBinary(const Value& left, const Value& right, char op) const;
    void setValue(const std::string& name, const Value& value);
    void initializeData(const std::string& name, const Value& value);
    Value getValue(const std::string& name) const;
    bool hasValue(const std::string& name) const;
    void copyValue(const std::string& destination, const std::string& source);
    void setString(const std::string& name, const std::string& value);
    std::string getString(const std::string& name) const;
    static std::chrono::milliseconds parseDelayMilliseconds(const std::string& text);
    void setNumber(const std::string& name, double value);
    double getNumber(const std::string& name) const;
    std::string sendWithIdLocation(const std::string& event, std::chrono::milliseconds delay, const std::string& location);
    const std::string& currentEventName() const noexcept { return current_event_; }
    bool isActive(const std::string& id) const;
    bool isFinished() const noexcept { return finished_; }
    const std::string& finalState() const noexcept { return final_; }
private:
    ExternalFunction external_function_;
    bool enter(int index, bool descend = true);
    bool transition(const std::string& event);
    bool activeAncestor(int index) const;
    bool descendant(int child, int ancestor) const;
    int commonAncestor(int a, int b) const;
    void exit(int index);
    void stabilize();
    void checkCompletion();
    void startInvocations();
    void completeInvocations();
    std::vector<State> states_;
    std::vector<Transition> transitions_;
    std::vector<int> initial_;
    std::vector<bool> active_;
    std::vector<std::vector<int>> history_;
    std::deque<std::string> internal_;
    std::deque<std::string> external_;
    std::deque<std::vector<Value>> external_payloads_;
    std::deque<EventMetadata> external_metadata_;
    EventMetadata current_event_metadata_;
    std::vector<Value> current_event_payload_;
    struct Scheduled { std::string event; std::chrono::steady_clock::time_point due; std::string sendid; Value payload; };
    std::vector<Scheduled> scheduled_;
    std::map<std::string, Value> values_;
    std::map<std::string, std::vector<Value>> arrays_;
    std::size_t next_send_id_ = 0;
    std::string final_;
    struct Invocation { int owner; std::string id; std::function<StateMachine(const StateMachine&)> factory; bool autoforward; std::string idlocation; std::function<void(StateMachine&, const Value&)> finalize; std::unique_ptr<StateMachine> child; bool completed=false; };
    std::vector<Invocation> invocations_;
    std::function<void(const std::string&, const Value&, const EventMetadata&)> parent_event_callback_;
    std::vector<Scheduled> parent_scheduled_;
    Value final_data_;
    std::string current_event_;
    std::string current_event_type_;
    std::string session_id_="1";
    std::string machine_name_;
    Value current_event_data_;
    std::map<std::string, Value> pending_done_data_;
    std::vector<bool> completion_sent_;
    std::vector<bool> data_initialized_;
    bool initialization_error_ = false;
    bool finished_ = false;
    bool valid_ = true;
    bool exhausted_ = false;
};
}
#endif
