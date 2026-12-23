#include "StateMachine.hpp"
#include <cmath>
#include <stdexcept>
#include <sstream>
#include <algorithm>
#include <codecvt>
#include <locale>
#include <sstream>
#include <iomanip>
#include <cstdlib>
#include <cerrno>
#include <limits>
#include <cctype>
#include <algorithm>
#include <codecvt>
#include <locale>
#include <sstream>
#include <iomanip>
#include <utility>
namespace escxml {
void StateMachine::setExternalFunction(ExternalFunction callback) { external_function_=std::move(callback); }
Value StateMachine::callExternal(const std::string& name, const std::vector<Value>& args) const {
    if(!external_function_) throw std::runtime_error("ESCXML C++ external callback missing: " + name);
    return external_function_(name,args);
}
StateMachine::StateMachine(std::vector<State> states, std::vector<Transition> transitions,
                         std::vector<int> initial)
    : states_(std::move(states)), transitions_(std::move(transitions)),
      initial_(std::move(initial)), active_(states_.size(), false), history_(states_.size()) {
    for (std::size_t i=0;i<states_.size();++i) {
        int p=states_[i].parent;
        if (p>=static_cast<int>(states_.size()) || p==static_cast<int>(i)) valid_=false;
        for (int c: states_[i].initial) if (c<0 || c>=static_cast<int>(states_.size())) valid_=false;
    }
    for (const auto& t: transitions_)
        if (t.source<0 || t.target<-1 || t.source>=static_cast<int>(states_.size()) || t.target>=static_cast<int>(states_.size())) valid_=false;
}
bool StateMachine::descendant(int child,int ancestor) const {
    for (int i=child, steps=0;i>=0 && steps<=static_cast<int>(states_.size());i=states_[i].parent,++steps)
        if (i==ancestor) return true;
    return false;
}
int StateMachine::commonAncestor(int a,int b) const {
    for(int i=a;i>=0;i=states_[i].parent) if(descendant(b,i)) return i;
    return -1;
}
bool StateMachine::activeAncestor(int index) const {
    for(int i=index;i>=0;i=states_[i].parent) if(active_[i]) return true;
    return false;
}
void StateMachine::exit(int index) {
    if (!active_[index]) return;
    for(std::size_t h=0;h<states_.size();++h) {
        if(states_[h].parent!=index || (states_[h].kind!=Kind::shallow_history && states_[h].kind!=Kind::deep_history)) continue;
        history_[h].clear();
        for(std::size_t i=0;i<states_.size();++i)
            if(active_[i] && i!=static_cast<std::size_t>(index) &&
               (states_[h].kind==Kind::deep_history ? descendant(static_cast<int>(i),index) : states_[i].parent==index))
                history_[h].push_back(static_cast<int>(i));
    }
    // SCXML exits active siblings in reverse document order. The outer
    // microstep orders exit roots; recursive child exits must do the same.
    for(std::size_t i=states_.size();i>0;--i) {
        const std::size_t child=i-1;
        if (states_[child].parent!=index || !active_[child]) continue;
        exit(static_cast<int>(child));
    }
    if (!active_[index]) return;
    if(states_[index].onexit) states_[index].onexit(*this);
    active_[index]=false;
    for(auto& inv:invocations_) if(inv.owner==index) {
        // Preserve completion of a child that already finished and sent events
        // to its parent. Its notification must follow those external events.
        if(inv.child && !inv.completed && inv.child->isFinished()) {
            inv.completed=true;
            const std::string event="done.invoke."+inv.id;
            pending_done_data_[event]=inv.child->finalData();
            internal_.push_back(event);
        }
        inv.child.reset();
    }
}
bool StateMachine::enter(int index,bool descend) {
    if(index<0 || index>=static_cast<int>(states_.size())) return false;
    const auto& s=states_[index];
    if(s.kind==Kind::shallow_history || s.kind==Kind::deep_history) {
        if(!history_[index].empty()) {
            for(int child: history_[index]) {
                std::vector<int> path;
                for(int i=child;i>=0 && i!=s.parent;i=states_[i].parent) path.push_back(i);
                for(auto it=path.rbegin();it!=path.rend();++it)
                    if(!enter(*it, s.kind==Kind::shallow_history && it+1==path.rend())) return false;
            }
            return true;
        }
        if(s.initial_action) s.initial_action(*this);
        for(int child:s.initial) if(!enter(child)) return false;
        return true;
    }
    if(active_[index]) return true;
    active_[index]=true;
    if(s.data_init && !data_initialized_[index]) { s.data_init(*this); data_initialized_[index]=true; }
    if(s.onentry) s.onentry(*this);
    if(s.final_state && s.parent<0) {final_data_=s.done_data?s.done_data(*this):Value::undefinedValue();finished_=true;final_=s.id;}
    if(descend) {
        if(s.initial_action) s.initial_action(*this);
        if(s.kind==Kind::parallel) {
            for(std::size_t i=0;i<states_.size();++i)
                if(states_[i].parent==index && states_[i].kind!=Kind::shallow_history && states_[i].kind!=Kind::deep_history)
                    if(!enter(static_cast<int>(i))) return false;
        } else {
            for(int child:s.initial) {
                // Initial targets may be descendants rather than direct children.
                // Enter their ancestor path without taking intermediate defaults.
                std::vector<int> path;
                for(int p=child;p>=0 && p!=index;p=states_[p].parent) path.push_back(p);
                if(path.empty() || states_[path.back()].parent!=index) return false;
                for(auto it=path.rbegin();it!=path.rend();++it)
                    if(!enter(*it, it+1==path.rend())) return false;
            }
        }
    }
    return true;
}
bool StateMachine::transition(const std::string& event) {
    // Select a maximal conflict-free set. Descendants preempt ancestors;
    // independent parallel regions may take transitions in the same microstep.
    struct Candidate { const Transition* t; int depth; int domain; std::vector<int> exits; };
    std::vector<Candidate> candidates;
    for(const auto& t:transitions_) {
        if(!active_[t.source]) continue;
        const std::string& descriptor=t.event;
        bool match=(descriptor==event);
        if(!match && !descriptor.empty() && !event.empty()) {
            if(descriptor=="*") match=true;
            else if(descriptor.size()>2 && descriptor.compare(descriptor.size()-2,2,".*")==0) {
                const std::string prefix=descriptor.substr(0,descriptor.size()-2);
                match=event==prefix || (event.size()>prefix.size() && event.compare(0,prefix.size(),prefix)==0 && event[prefix.size()]=='.');
            } else match=event.size()>descriptor.size() && event.compare(0,descriptor.size(),descriptor)==0 && event[descriptor.size()]=='.';
        }
        if(!match) continue;
        // Failed guards are false and publish a platform error on the internal
        // queue. Do not recursively re-report while processing that error.
        if(t.guard) {
            bool enabled=false;
            try { enabled=t.guard(*this); }
            catch(const std::exception&) {
                if(current_event_!="error.execution" &&
                   std::find(internal_.begin(),internal_.end(),"error.execution")==internal_.end())
                    raise("error.execution");
            }
            if(!enabled) continue;
        }
        int depth=0;
        for(int i=t.source;i>=0;i=states_[i].parent) ++depth;
        int domain=t.target<0 ? -2 : (t.internal && states_[t.source].kind==Kind::compound && t.target!=t.source && descendant(t.target,t.source) ? t.source : commonAncestor(states_[t.source].parent,states_[t.target].parent));
        Candidate c{&t,depth,domain,{}};
        if(t.target>=0) {
            for(std::size_t i=0;i<states_.size();++i) {
                if(!active_[i]) continue;
                if(domain<0 || (static_cast<int>(i)!=domain && descendant(static_cast<int>(i),domain)))
                    c.exits.push_back(static_cast<int>(i));
            }
        }
        candidates.push_back(std::move(c));
    }
    std::stable_sort(candidates.begin(),candidates.end(),[](const Candidate& a,const Candidate& b){return a.depth>b.depth;});
    std::vector<Candidate> chosen;
    for(const auto& c:candidates) {
        bool conflict=false;
        for(const auto& x:chosen) {
            // Only one transition per source ancestry chain, including targetless.
            if(descendant(c.t->source,x.t->source) || descendant(x.t->source,c.t->source)) {conflict=true;break;}
            for(int i:c.exits) if(std::find(x.exits.begin(),x.exits.end(),i)!=x.exits.end()) {conflict=true;break;}
            if(conflict) break;
        }
        if(!conflict) chosen.push_back(c);
    }
    if(chosen.empty()) return false;
    // Global exits precede all transition actions. Exit deepest states first.
    std::vector<int> exits;
    for(const auto& c:chosen) for(int i:c.exits)
        if(std::find(exits.begin(),exits.end(),i)==exits.end()) exits.push_back(i);
    auto depthOf=[this](int i){int d=0;for(;i>=0;i=states_[i].parent)++d;return d;};
    std::sort(exits.begin(),exits.end(),[&](int a,int b){
        if(depthOf(a)!=depthOf(b)) return depthOf(a)>depthOf(b);
        return a>b;
    });
    for(int i:exits) {
        bool parentExiting=false;
        for(int a=states_[i].parent;a>=0;a=states_[a].parent)
            if(std::find(exits.begin(),exits.end(),a)!=exits.end()) {parentExiting=true;break;}
        if(!parentExiting && active_[i]) exit(i);
    }
    // Transition content is in document order, not priority order.
    std::sort(chosen.begin(),chosen.end(),[this](const Candidate& a,const Candidate& b){
        return a.t-&transitions_[0] < b.t-&transitions_[0];
    });
    for(const auto& c:chosen) if(c.t->action) c.t->action(*this);
    // Build ordered entry paths; enter ancestors without default closure until leaf.
    for(const auto& c:chosen) {
        if(c.t->target<0) continue;
        std::vector<int> path;
        for(int i=c.t->target;i>=0 && i!=c.domain;i=states_[i].parent) path.push_back(i);
        for(auto it=path.rbegin();it!=path.rend();++it)
            if(!enter(*it,it+1==path.rend())) {valid_=false;return false;}
    }
    // A transition targeting one region of a newly entered parallel must
    // also enter the other regions' initial configurations.
    for(std::size_t p=0;p<states_.size();++p) {
        if(!active_[p] || states_[p].kind!=Kind::parallel) continue;
        for(std::size_t child=0;child<states_.size();++child) {
            if(states_[child].parent!=static_cast<int>(p) ||
               states_[child].kind==Kind::shallow_history ||
               states_[child].kind==Kind::deep_history || active_[child]) continue;
            if(!enter(static_cast<int>(child))) {valid_=false;return false;}
        }
    }
    checkCompletion();
    return true;
}
void StateMachine::checkCompletion() {
    for(std::size_t i=0;i<states_.size();++i) {
        if(!active_[i] || states_[i].kind!=Kind::compound || completion_sent_[i]) continue;
        bool completed=false;
        for(std::size_t c=0;c<states_.size();++c)
            if(states_[c].parent==static_cast<int>(i) && active_[c] && states_[c].final_state) completed=true;
        if(completed) {
            const std::string event="done.state."+states_[i].id;
            for(std::size_t c=0;c<states_.size();++c) if(states_[c].parent==static_cast<int>(i) && active_[c] && states_[c].final_state && states_[c].done_data) {
                try { pending_done_data_[event]=states_[c].done_data(*this); }
                catch(const std::exception&) { pending_done_data_[event]=Value::undefinedValue(); raise("error.execution"); }
            }
            completion_sent_[i]=true; raise(event);
        }
    }
    for(std::size_t i=0;i<states_.size();++i) {
        if(!active_[i] || states_[i].kind!=Kind::parallel) continue;
        bool complete=true;
        for(std::size_t c=0;c<states_.size();++c) {
            if(states_[c].parent!=static_cast<int>(i)) continue;
            bool finalChild=false;
            for(std::size_t f=0;f<states_.size();++f)
                if(active_[f] && states_[f].final_state && descendant(static_cast<int>(f),static_cast<int>(c))) finalChild=true;
            if(!finalChild) complete=false;
        }
        if(complete) raise("done.state."+states_[i].id);
    }
}
void StateMachine::stabilize() {
    for(std::size_t n=0;n<1024 && !finished_;++n) {
        if(!transition("")) return;
        if(n==1023) exhausted_=true;
    }
}
Status StateMachine::initialize() {
    if(!valid_) return Status::invalid_definition;
    std::fill(active_.begin(),active_.end(),false);
    for(auto& h:history_) h.clear();
    data_initialized_.assign(states_.size(),false);
    completion_sent_.assign(states_.size(),false); pending_done_data_.clear(); current_event_data_=Value::undefinedValue();
    for(auto& inv:invocations_) { inv.child.reset(); inv.completed=false; }
    final_data_=Value::undefinedValue();
    internal_.clear();external_.clear();external_payloads_.clear();external_metadata_.clear();current_event_payload_.clear();scheduled_.clear();parent_scheduled_.clear();next_send_id_=0;final_.clear();current_event_.clear();finished_=false;exhausted_=false;
    if(initialization_error_) raise("error.execution");
    for(int i:initial_) {
        // Root initial targets may name nested descendants. Enter each ancestor
        // before the leaf, without taking an intermediate default transition.
        if(i<0 || i>=static_cast<int>(states_.size())) return Status::invalid_definition;
        std::vector<int> path;
        for(int p=i;p>=0;p=states_[p].parent) path.push_back(p);
        for(auto it=path.rbegin();it!=path.rend();++it)
            if(!enter(*it,it+1==path.rend())) return Status::invalid_definition;
    }
    if(finished_) {
        // Termination exits the final state before notifying its invoker.
        for(std::size_t i=states_.size();i>0;--i)
            if(active_[i-1]) exit(static_cast<int>(i-1));
    }
    checkCompletion();stabilize();startInvocations();
    if(!internal_.empty() || !external_.empty()) return process();
    return exhausted_ ? Status::step_limit : Status::processed;
}
bool StateMachine::hasPendingTimers() const noexcept {
    if(!scheduled_.empty() || !parent_scheduled_.empty()) return true;
    for(const auto& inv:invocations_) if(inv.child && !inv.completed && inv.child->hasPendingTimers()) return true;
    return false;
}

void StateMachine::sendValueToParent(const std::string& event,const Value& payload) {
    if(!parent_event_callback_) throw std::runtime_error("#_parent requires invoked child");
    parent_event_callback_(event,payload,{});
}
Status StateMachine::dispatchWithMetadata(const std::string& event,const Value& payload,const EventMetadata& meta) {
    if(!valid_) return Status::invalid_definition;
    external_.push_back(event);external_payloads_.push_back({payload});external_metadata_.push_back(meta);
    return process();
}
static std::string ecmaEventString(const Value& value) {
    switch(value.type) {
    case Value::Type::undefined: return "undefined";
    case Value::Type::null_value: return "null";
    case Value::Type::boolean: return value.boolean?"true":"false";
    case Value::Type::string: return value.text;
    case Value::Type::number: {std::ostringstream out;out.precision(15);out<<value.number;return out.str();}
    }
    return "undefined";
}
Value StateMachine::serializeCurrentEvent(const std::string& fields,const std::string& separator) const {
    std::string result;
    std::istringstream input(fields);
    std::string field;
    while(std::getline(input,field,',')) {
        if(!result.empty()) result+=separator;
        result+=field+"=";
        if(field=="name") result+=current_event_.empty()?"undefined":current_event_;
        else if(field=="type") result+=current_event_type_.empty()?"undefined":current_event_type_;
        else if(field=="sendid") result+=current_event_metadata_.sendid.empty()?"undefined":current_event_metadata_.sendid;
        else if(field=="origin") result+=current_event_metadata_.origin.empty()?"undefined":current_event_metadata_.origin;
        else if(field=="origintype") result+=current_event_metadata_.origintype.empty()?"undefined":current_event_metadata_.origintype;
        else if(field=="invokeid") result+=current_event_metadata_.invokeid.empty()?"undefined":current_event_metadata_.invokeid;
        else if(field=="data") result+=ecmaEventString(current_event_data_);
        else throw std::runtime_error("unsupported event field");
    }
    return Value::stringValue(result);
}

void StateMachine::sendToInvokedChild(const std::string& id,const std::string& event) {
    for(auto& inv:invocations_) if(inv.id==id && inv.child && !inv.completed && active_[inv.owner]) {
        EventMetadata meta;
        meta.origin=std::string("#_scxml_")+session_id_;
        meta.origintype="http://www.w3.org/TR/scxml/#SCXMLEventProcessor";
        inv.child->dispatchWithMetadata(event,Value::undefinedValue(),meta);
        return;
    }
    raise("error.communication");
}
void StateMachine::sendToParent(const std::string& event,std::chrono::milliseconds delay) {
    if(!parent_event_callback_) throw std::runtime_error("#_parent requires invoked child");
    if(delay.count()<=0) parent_event_callback_(event,Value::undefinedValue(),{});
    else parent_scheduled_.push_back({event,std::chrono::steady_clock::now()+delay,{}});
}
std::chrono::milliseconds StateMachine::timeUntilNextTimer() const {
    auto next=std::chrono::steady_clock::time_point::max();
    for(const auto& timer:scheduled_) if(timer.due<next) next=timer.due;
    for(const auto& timer:parent_scheduled_) if(timer.due<next) next=timer.due;
    for(const auto& inv:invocations_) if(inv.child && !inv.completed && inv.child->hasPendingTimers()) {
        const auto candidate=std::chrono::steady_clock::now()+inv.child->timeUntilNextTimer();
        if(candidate<next) next=candidate;
    }
    if(next==std::chrono::steady_clock::time_point::max()) return std::chrono::milliseconds(0);
    const auto now=std::chrono::steady_clock::now();
    if(next<=now) return std::chrono::milliseconds(0);
    return std::chrono::duration_cast<std::chrono::milliseconds>(next-now)+std::chrono::milliseconds(1);
}
void StateMachine::raise(const std::string& event) {internal_.push_back(event);}
std::chrono::milliseconds StateMachine::parseDelayMilliseconds(const std::string& text) {
    std::size_t used=0;
    try {
        const double number=std::stod(text,&used);
        const std::string unit=text.substr(used);
        if((unit!="s" && unit!="ms") || !std::isfinite(number) || number<0 || number>1e9)
            return std::chrono::milliseconds(-1);
        return std::chrono::milliseconds(static_cast<long long>(std::llround(number*(unit=="s"?1000.0:1.0))));
    } catch(const std::exception&) { return std::chrono::milliseconds(-1); }
}
void StateMachine::send(const std::string& event, std::chrono::milliseconds delay, const std::string& sendid) {
    if(delay.count()<=0) {
        external_.push_back(event); external_payloads_.emplace_back();
        EventMetadata meta; meta.origin=std::string("#_scxml_")+session_id_;
        meta.origintype="http://www.w3.org/TR/scxml/#SCXMLEventProcessor";
        meta.sendid=sendid;
        external_metadata_.push_back(std::move(meta));
    }
    else scheduled_.push_back({event,std::chrono::steady_clock::now()+delay,sendid});
}
void StateMachine::sendToCurrentEventOrigin(const std::string& event) {
    const std::string& origin=current_event_metadata_.origin;
    const std::string& type=current_event_metadata_.origintype;
    if(origin!=std::string("#_scxml_")+session_id_ ||
       (type!="http://www.w3.org/TR/scxml/#SCXMLEventProcessor" && type!="http://www.w3.org/TR/scxml")) {
        raise("error.communication");
        return;
    }
    send(event,std::chrono::milliseconds(0));
}
void StateMachine::sendPayloadDelayed(const std::string& event, const Value& payload, std::chrono::milliseconds delay) {
    if(delay.count()<=0) { sendPayload(event,payload); return; }
    Scheduled item; item.event=event; item.due=std::chrono::steady_clock::now()+delay;
    item.payload=payload; scheduled_.push_back(std::move(item));
}
void StateMachine::sendPayload(const std::string& event, const Value& payload) {
    external_.push_back(event); external_payloads_.push_back({payload});
    EventMetadata meta; meta.origin=std::string("#_scxml_")+session_id_;
    meta.origintype="http://www.w3.org/TR/scxml/#SCXMLEventProcessor";
    external_metadata_.push_back(std::move(meta));
}
Value StateMachine::currentEventDataProperty(const std::string& key) const {
    if(current_event_data_.type!=Value::Type::object) return Value::undefinedValue();
    auto it=current_event_data_.properties.find(key);
    return it==current_event_data_.properties.end()?Value::undefinedValue():it->second;
}
void StateMachine::sendArray(const std::string& event, const std::vector<Value>& data) {
    external_.push_back(event); external_payloads_.push_back(data); external_metadata_.emplace_back();
}
Value Value::stringValue(const std::string& x) {
    Value v; v.type=Type::string; v.text=x;
    std::wstring_convert<std::codecvt_utf8_utf16<char16_t>,char16_t> convert;
    v.utf16=convert.from_bytes(x);
    if(v.utf16.size()>512) throw std::out_of_range("UTF-16 string capacity exceeded");
    return v;
}
Value Value::codeUnitValue(char16_t unit) {
    Value v; v.type=Type::string; v.utf16.assign(1,unit);
    if(unit<0x80) v.text.assign(1,static_cast<char>(unit));
    else if(unit>=0xD800 && unit<=0xDFFF) v.text="";
    else { std::wstring_convert<std::codecvt_utf8_utf16<char16_t>,char16_t> cv; v.text=cv.to_bytes(v.utf16); }
    return v;
}
bool Value::strictEquals(const Value& other) const {
    if(type!=other.type) return false;
    switch(type) {
    case Type::undefined: case Type::null_value: return true;
    case Type::boolean: return boolean==other.boolean;
    case Type::number: return number==other.number;
    case Type::string: return utf16==other.utf16;
    }
    return false;
}
bool Value::truthy() const {
    switch(type) {
    case Type::undefined: case Type::null_value: return false;
    case Type::boolean: return boolean;
    case Type::number: return number!=0.0 && !std::isnan(number);
    case Type::string: return !text.empty();
    }
    return false;
}
// Bounded scalar conversion: decimal strings, surrounding ASCII whitespace, and empty strings.
static double scalarNumber(const Value& v) {
    if(v.type==Value::Type::number) return v.number;
    if(v.type==Value::Type::boolean) return v.boolean ? 1.0 : 0.0;
    if(v.type==Value::Type::null_value) return 0.0;
    if(v.type==Value::Type::undefined) return std::numeric_limits<double>::quiet_NaN();
    const std::string& t=v.text;
    std::size_t first=0,last=t.size();
    while(first<last && (t[first]==' ' || t[first]=='\t' || t[first]=='\n' || t[first]=='\r')) ++first;
    while(last>first && (t[last-1]==' ' || t[last-1]=='\t' || t[last-1]=='\n' || t[last-1]=='\r')) --last;
    if(first==last) return 0.0;
    const std::string token=t.substr(first,last-first);
    if(token=="Infinity" || token=="+Infinity") return std::numeric_limits<double>::infinity();
    if(token=="-Infinity") return -std::numeric_limits<double>::infinity();
    if(token.size()>2 && token[0]=='0' && (token[1]=='x'||token[1]=='X'||token[1]=='b'||token[1]=='B'||token[1]=='o'||token[1]=='O')) {
        const int base=(token[1]=='x'||token[1]=='X')?16:(token[1]=='b'||token[1]=='B')?2:8;
        double n=0.0;
        for(std::size_t j=2;j<token.size();++j) {
            const unsigned char c=static_cast<unsigned char>(token[j]);
            const int digit=c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:c>='A'&&c<='F'?c-'A'+10:-1;
            if(digit<0||digit>=base) return std::numeric_limits<double>::quiet_NaN();
            n=n*base+digit;
        }
        return n;
    }
    // Decimal grammar is validated before strtod; locale-specific forms fail closed.
    std::size_t i=0;
    if(token[i]=='+' || token[i]=='-') ++i;
    bool digits=false;
    while(i<token.size() && std::isdigit(static_cast<unsigned char>(token[i]))) {digits=true;++i;}
    if(i<token.size() && token[i]=='.') {
        ++i;
        while(i<token.size() && std::isdigit(static_cast<unsigned char>(token[i]))) {digits=true;++i;}
    }
    if(!digits) return std::numeric_limits<double>::quiet_NaN();
    if(i<token.size() && (token[i]=='e' || token[i]=='E')) {
        ++i;
        if(i<token.size() && (token[i]=='+' || token[i]=='-')) ++i;
        const std::size_t start=i;
        while(i<token.size() && std::isdigit(static_cast<unsigned char>(token[i]))) ++i;
        if(start==i) return std::numeric_limits<double>::quiet_NaN();
    }
    if(i!=token.size()) return std::numeric_limits<double>::quiet_NaN();
    char* end=nullptr;
    const double result=std::strtod(token.c_str(),&end);
    return end && *end=='\0' ? result : std::numeric_limits<double>::quiet_NaN();
}
bool Value::abstractEquals(const Value& other) const {
    if(type==other.type) return strictEquals(other);
    if((type==Type::null_value && other.type==Type::undefined) ||
       (type==Type::undefined && other.type==Type::null_value)) return true;
    if(type==Type::boolean) return Value::numberValue(boolean ? 1.0 : 0.0).abstractEquals(other);
    if(other.type==Type::boolean) return abstractEquals(Value::numberValue(other.boolean ? 1.0 : 0.0));
    if((type==Type::number && other.type==Type::string) ||
       (type==Type::string && other.type==Type::number))
        return scalarNumber(*this)==scalarNumber(other);
    return false;
}
bool Value::relationalCompare(const Value& other, const std::string& op) const {
    if(type==Type::string && other.type==Type::string) {
        if(op=="<") return utf16<other.utf16;
        if(op=="<=") return utf16<=other.utf16;
        if(op==">") return utf16>other.utf16;
        if(op==">=") return utf16>=other.utf16;
    }
    if(type==Type::number && other.type==Type::number) {
        if(op=="<") return number<other.number;
        if(op=="<=") return number<=other.number;
        if(op==">") return number>other.number;
        if(op==">=") return number>=other.number;
    }
    if((type==Type::number || type==Type::string || type==Type::boolean || type==Type::null_value || type==Type::undefined) &&
       (other.type==Type::number || other.type==Type::string || other.type==Type::boolean || other.type==Type::null_value || other.type==Type::undefined)) {
        const double a=scalarNumber(*this), b=scalarNumber(other);
        if(op=="<") return a<b;
        if(op=="<=") return a<=b;
        if(op==">") return a>b;
        if(op==">=") return a>=b;
    }
    return false;
}
void StateMachine::setArray(const std::string& name, const std::vector<Value>& elements) {
    if(elements.size()>16) throw std::out_of_range("array capacity 16 exceeded");
    arrays_[name]=elements;
}
Value StateMachine::arrayAt(const std::string& name, std::size_t index) const {
    const auto it=arrays_.find(name);
    if(it==arrays_.end() || index>=it->second.size()) return Value::undefinedValue();
    return it->second[index];
}
void StateMachine::arraySet(const std::string& name, std::size_t index, const Value& value) {
    auto it=arrays_.find(name);
    if(it==arrays_.end()) throw std::out_of_range("array assignment to unknown array");
    if(index>=16U) throw std::out_of_range("array capacity 16 exceeded");
    // ECMAScript indexed writes extend length; skipped slots are Undefined.
    if(index>=it->second.size()) it->second.resize(index+1U, Value::undefinedValue());
    it->second[index]=value;
}
bool StateMachine::hasArray(const std::string& name) const { return arrays_.find(name)!=arrays_.end(); }
std::size_t StateMachine::arrayLength(const std::string& name) const {
    const auto it=arrays_.find(name);
    return it==arrays_.end() ? 0 : it->second.size();
}
std::size_t StateMachine::arrayPush(const std::string& name, const Value& value) {
    auto& a=arrays_.at(name);
    if(a.size()>=16) throw std::out_of_range("array capacity 16 exceeded");
    a.push_back(value); return a.size();
}
Value StateMachine::arrayPop(const std::string& name) {
    auto& a=arrays_.at(name);
    if(a.empty()) return Value::undefinedValue();
    Value result=a.back(); a.pop_back(); return result;
}
std::size_t StateMachine::arrayUnshift(const std::string& name, const Value& value) {
    auto& a=arrays_.at(name);
    if(a.size()>=16) throw std::out_of_range("array capacity 16 exceeded");
    a.insert(a.begin(),value); return a.size();
}
Value StateMachine::arrayShift(const std::string& name) {
    auto& a=arrays_.at(name);
    if(a.empty()) return Value::undefinedValue();
    Value result=a.front(); a.erase(a.begin()); return result;
}
static long searchStart(long from, std::size_t size) {
    if(from<0) { const long n=static_cast<long>(size); return from < -n ? 0 : n+from; }
    return from;
}
long StateMachine::arrayIndexOf(const std::string& name, const Value& value, long from) const {
    const auto& a=arrays_.at(name); long start=searchStart(from,a.size());
    for(long i=start;i<static_cast<long>(a.size());++i)
        if(a[static_cast<std::size_t>(i)].strictEquals(value)) return i;
    return -1;
}
long StateMachine::arrayLastIndexOf(const std::string& name, const Value& value, long from) const {
    const auto& a=arrays_.at(name);
    if(a.empty()) return -1;
    long start=from<0 ? static_cast<long>(a.size())+from : from;
    if(start>=static_cast<long>(a.size())) start=static_cast<long>(a.size())-1;
    for(long i=start;i>=0;--i)
        if(a[static_cast<std::size_t>(i)].strictEquals(value)) return i;
    return -1;
}
bool StateMachine::arrayIncludes(const std::string& name, const Value& value, long from) const {
    const auto& a=arrays_.at(name); long start=searchStart(from,a.size());
    for(long i=start;i<static_cast<long>(a.size());++i) {
        const Value& item=a[static_cast<std::size_t>(i)];
        if(item.strictEquals(value) || (item.type==Value::Type::number && value.type==Value::Type::number && std::isnan(item.number) && std::isnan(value.number))) return true;
    }
    return false;
}
static std::size_t arrayBound(long pos, std::size_t length) {
    if(pos<0) { const long n=static_cast<long>(length); return static_cast<std::size_t>(pos < -n ? 0 : n+pos); }
    return static_cast<std::size_t>(pos)>=length ? length : static_cast<std::size_t>(pos);
}
void StateMachine::arrayCopy(const std::string& destination, const std::string& source) {
    const auto copy=arrays_.at(source); arrays_[destination]=copy;
}
void StateMachine::arraySlice(const std::string& destination, const std::string& source, long start, long end) {
    const auto original=arrays_.at(source);
    const auto first=arrayBound(start,original.size()), last=arrayBound(end,original.size());
    if(first>=last) { arrays_[destination].clear(); return; }
    arrays_[destination]=std::vector<Value>(original.begin()+first,original.begin()+last);
}
void StateMachine::arrayConcat(const std::string& destination, const std::string& left, const std::string& right) {
    auto result=arrays_.at(left); const auto second=arrays_.at(right);
    if(result.size()+second.size()>16) throw std::out_of_range("array capacity 16 exceeded");
    result.insert(result.end(),second.begin(),second.end()); arrays_[destination]=result;
}
void StateMachine::arrayReverse(const std::string& name) {
    auto& a=arrays_.at(name); std::reverse(a.begin(),a.end());
}
void StateMachine::arrayFill(const std::string& name, const Value& value, long start, long end) {
    auto& a=arrays_.at(name); const auto first=arrayBound(start,a.size()),last=arrayBound(end,a.size());
    for(auto i=first;i<last;++i) a[i]=value;
}
void StateMachine::arrayCopyWithin(const std::string& name, long target, long start, long end) {
    auto& a=arrays_.at(name); const auto t=arrayBound(target,a.size()), first=arrayBound(start,a.size()),last=arrayBound(end,a.size());
    if(first>=last || t>=a.size()) return;
    const auto count=std::min(last-first,a.size()-t);
    const auto snapshot=a;
    for(std::size_t i=0;i<count;++i) a[t+i]=snapshot[first+i];
}
void StateMachine::arraySortNumeric(const std::string& name) {
    auto& a=arrays_.at(name);
    for(const auto& v:a) if(v.type!=Value::Type::number) throw std::invalid_argument("numeric sort requires numbers");
    std::stable_sort(a.begin(),a.end(),[](const Value& x,const Value& y){return x.number<y.number;});
}
void StateMachine::arraySplice(const std::string& destination, const std::string& source, long start, long count, const std::vector<Value>& inserted) {
    const auto original=arrays_.at(source);
    const auto first=arrayBound(start,original.size());
    const auto removed=std::min(static_cast<std::size_t>(count<0?0:count),original.size()-first);
    if(original.size()-removed+inserted.size()>16) throw std::out_of_range("array capacity 16 exceeded");
    std::vector<Value> result(original.begin(),original.begin()+first);
    result.insert(result.end(),inserted.begin(),inserted.end());
    result.insert(result.end(),original.begin()+first+removed,original.end());
    arrays_[source]=result;
    if(destination!=source) arrays_[destination]=std::vector<Value>(original.begin()+first,original.begin()+first+removed);
}
static std::size_t checkedArrayIndex(const Value& v) {
    if(v.type!=Value::Type::number || !std::isfinite(v.number) || v.number<0 || v.number!=std::floor(v.number) || v.number>=16)
        throw std::out_of_range("invalid array index");
    return static_cast<std::size_t>(v.number);
}
Value StateMachine::arrayAtExpression(const std::string& name, const Value& index) const {
    if(index.type!=Value::Type::number || !std::isfinite(index.number) || index.number<0 ||
       index.number!=std::floor(index.number) || index.number>=static_cast<double>(arrayLength(name)))
        return Value::undefinedValue();
    return arrayAt(name,static_cast<std::size_t>(index.number));
}
Value StateMachine::arrayAtDynamic(const std::string& name, const std::string& variable) const {
    return arrayAt(name,checkedArrayIndex(getValue(variable)));
}
void StateMachine::arraySetDynamic(const std::string& name, const std::string& variable, const Value& value) {
    arraySet(name,checkedArrayIndex(getValue(variable)),value);
}
std::size_t StateMachine::stringLength(const std::string& name) const {
    const Value v=getValue(name); return v.type==Value::Type::string ? v.utf16.size() : 0;
}
Value StateMachine::stringAt(const std::string& name,long index) const {
    const Value v=getValue(name);
    if(v.type!=Value::Type::string || index<0 || static_cast<std::size_t>(index)>=v.utf16.size()) return Value::undefinedValue();
    return Value::codeUnitValue(v.utf16[static_cast<std::size_t>(index)]);
}
Value StateMachine::stringCharAt(const std::string& name,long index) const {
    const Value result=stringAt(name,index);
    return result.type==Value::Type::undefined ? Value::stringValue("") : result;
}
Value StateMachine::stringCharCodeAt(const std::string& name,long index) const {
    const Value v=getValue(name);
    if(v.type!=Value::Type::string || index<0 || static_cast<std::size_t>(index)>=v.utf16.size())
        return Value::numberValue(std::numeric_limits<double>::quiet_NaN());
    return Value::numberValue(static_cast<double>(v.utf16[static_cast<std::size_t>(index)]));
}
Value StateMachine::stringFromCharCode(long code) { return Value::codeUnitValue(static_cast<char16_t>(static_cast<unsigned long>(code)&65535UL)); }
static std::size_t stringClamp(long n, std::size_t length) {
    if(n<0) return 0;
    return static_cast<unsigned long>(n)>=length ? length : static_cast<std::size_t>(n);
}
static Value fromUtf16(const std::u16string& text) {
    if(text.size()>64) return Value::undefinedValue();
    Value result; result.type=Value::Type::string; result.utf16=text;
    try { std::wstring_convert<std::codecvt_utf8_utf16<char16_t>,char16_t> cv; result.text=cv.to_bytes(text); }
    catch(const std::range_error&) { result.text=""; }
    return result;
}
Value StateMachine::stringOperation(const std::string& name, const std::string& operation, const Value& argument, long first, long second) const {
    const Value source=getValue(name);
    if(source.type!=Value::Type::string) return Value::undefinedValue();
    const auto& text=source.utf16;
    const auto n=text.size();
    if(operation=="substring" || operation=="slice" || operation=="substr") {
        std::size_t a=0,b=n;
        if(operation=="substring") {
            a=stringClamp(first,n); b=second==LONG_MAX?n:stringClamp(second,n);
            if(a>b) std::swap(a,b);
        } else {
            a=first<0 ? static_cast<std::size_t>(std::max(0L,static_cast<long>(n)+first)):stringClamp(first,n);
            if(operation=="substr") b=second==LONG_MAX?n:std::min(n,a+static_cast<std::size_t>(std::max(0L,second)));
            else b=second==LONG_MAX?n:(second<0 ? static_cast<std::size_t>(std::max(0L,static_cast<long>(n)+second)):stringClamp(second,n));
        }
        return fromUtf16(text.substr(a,b>a?b-a:0));
    }
    if(argument.type!=Value::Type::string) return Value::undefinedValue();
    const auto& pattern=argument.utf16;
    if(operation=="startsWith" || operation=="endsWith") {
        const auto pos=operation=="startsWith" ? stringClamp(first,n) : (pattern.size()>n ? n+1 : n-pattern.size());
        return Value::booleanValue(pos<=n && pattern.size()<=n-pos && text.compare(pos,pattern.size(),pattern)==0);
    }
    if(operation=="indexOf" || operation=="includes") {
        const auto found=text.find(pattern,stringClamp(first,n));
        return operation=="includes" ? Value::booleanValue(found!=std::u16string::npos) : Value::numberValue(found==std::u16string::npos?-1.0:static_cast<double>(found));
    }
    if(operation=="lastIndexOf") {
        const auto found=text.rfind(pattern,first==LONG_MAX?n:stringClamp(first,n));
        return Value::numberValue(found==std::u16string::npos?-1.0:static_cast<double>(found));
    }
    return Value::undefinedValue();
}
Value StateMachine::stringTransform(const std::string& name, const std::string& operation, const Value& search, const Value& replacement) const {
    const Value source=getValue(name);
    if(source.type!=Value::Type::string) return Value::undefinedValue();
    std::u16string result=source.utf16;
    if(operation=="replace" || operation=="replaceAll") {
        if(search.type!=Value::Type::string || replacement.type!=Value::Type::string) return Value::undefinedValue();
        const auto& needle=search.utf16;
        const auto& insert=replacement.utf16;
        if(needle.empty()) {
            if(operation=="replace") result=insert+result;
            else {
                std::u16string expanded=insert;
                for(char16_t unit:result) { expanded.push_back(unit); expanded+=insert; if(expanded.size()>64) return Value::undefinedValue(); }
                result=std::move(expanded);
            }
        } else {
            std::size_t pos=0;
            while((pos=result.find(needle,pos))!=std::u16string::npos) {
                if(result.size()-needle.size()+insert.size()>64) return Value::undefinedValue();
                result.replace(pos,needle.size(),insert);
                pos+=insert.size();
                if(operation=="replace") break;
            }
        }
    } else if(operation=="toUpperCase" || operation=="toLowerCase") {
        for(auto& ch:result) {
            if(operation=="toUpperCase" && ch>=u'a' && ch<=u'z') ch=static_cast<char16_t>(ch-32);
            else if(operation=="toLowerCase" && ch>=u'A' && ch<=u'Z') ch=static_cast<char16_t>(ch+32);
        }
    } else if(operation=="trim" || operation=="trimStart" || operation=="trimEnd") {
        const auto whitespace=[](char16_t ch){return ch==u' ' || ch==u'\t' || ch==u'\r' || ch==u'\n' || ch==0xFEFF || ch==0x00A0;};
        std::size_t begin=0,end=result.size();
        if(operation!="trimEnd") while(begin<end && whitespace(result[begin])) ++begin;
        if(operation!="trimStart") while(end>begin && whitespace(result[end-1])) --end;
        result=result.substr(begin,end-begin);
    } else if(operation=="concat") {
        if(search.type!=Value::Type::string) return Value::undefinedValue();
        result+=search.utf16;
    } else return Value::undefinedValue();
    return fromUtf16(result);
}
static bool regexEq(char16_t a,char16_t b,bool insensitive) {
    if(insensitive) {
        if(a>=u'A' && a<=u'Z') a=static_cast<char16_t>(a+32);
        if(b>=u'A' && b<=u'Z') b=static_cast<char16_t>(b+32);
    }
    return a==b;
}
static bool regexAt(const std::u16string& text,std::size_t pos,const std::u16string& pattern,bool insensitive,std::size_t& length) {
    std::size_t j=0,k=pos;
    if(!pattern.empty() && pattern[0]==u'^') { if(pos!=0) return false; ++j; }
    while(j<pattern.size()) {
        char16_t token=pattern[j++];
        if(token==u'$' && j==pattern.size()) { if(k!=text.size()) return false; length=k-pos; return true; }
        bool escaped=false;
        if(token==u'\\' && j<pattern.size()) { token=pattern[j++]; escaped=true; }
        if(k==text.size() || (!escaped && token==u'.' ? (text[k]==u'\n' || text[k]==u'\r') : !regexEq(text[k],token,insensitive))) return false;
        ++k;
    }
    length=k-pos; return true;
}
Value StateMachine::stringRegexReplace(const std::string& name,const std::string& pattern,const std::string& flags,const Value& replacement) const {
    const Value source=getValue(name);
    if(source.type!=Value::Type::string || replacement.type!=Value::Type::string) return Value::undefinedValue();
    const Value compiled=Value::stringValue(pattern);
    const auto& pat=compiled.utf16;
    const bool global=flags.find('g')!=std::string::npos;
    const bool insensitive=flags.find('i')!=std::string::npos;
    std::u16string result;
    const auto& text=source.utf16;
    std::size_t cursor=0;
    while(cursor<text.size()) {
        std::size_t matched=0;
        if(regexAt(text,cursor,pat,insensitive,matched)) {
            const auto& replacementText=replacement.utf16;
            for(std::size_t j=0;j<replacementText.size();++j) {
                if(replacementText[j]==u'$' && j+1<replacementText.size() && replacementText[j+1]==u'&') {
                    result.append(text,cursor,matched); ++j;
                } else result.push_back(replacementText[j]);
            }
            cursor+=matched;
            if(!global) { result.append(text,cursor,std::u16string::npos); break; }
            if(matched==0 && cursor<text.size()) result.push_back(text[cursor++]);
        } else result.push_back(text[cursor++]);
        if(result.size()>64) return Value::undefinedValue();
    }
    if(cursor==text.size() && pat==u"$") {
        std::size_t matched=0;
        if(regexAt(text,cursor,pat,insensitive,matched)) result+=replacement.utf16;
    }
    return fromUtf16(result);
}
double StateMachine::toNumber(const Value& value) const { return scalarNumber(value); }

Value StateMachine::ecmaMath(const std::string& f, const std::vector<Value>& a) const {
    using namespace std;
    if(f=="Date.now") {
        const auto now=chrono::system_clock::now().time_since_epoch();
        return Value::numberValue(static_cast<double>(chrono::duration_cast<chrono::milliseconds>(now).count()));
    }
    if(a.empty() || a.size()>2) throw invalid_argument("ECMAScript Math arity");
    const double x=toNumber(a[0]);
    const double y=a.size()==2?toNumber(a[1]):0.0;
    double r=numeric_limits<double>::quiet_NaN();
    if(f=="abs") r=fabs(x);
    else if(f=="floor") r=floor(x);
    else if(f=="ceil") r=ceil(x);
    else if(f=="sqrt") r=sqrt(x);
    else if(f=="pow") r=pow(x,y);
    else if(f=="trunc") r=trunc(x);
    else if(f=="min") r=(isnan(x)||isnan(y))?r:(x==y && x==0.0 ? (signbit(x)||signbit(y)?-0.0:0.0) : min(x,y));
    else if(f=="max") r=(isnan(x)||isnan(y))?r:(x==y && x==0.0 ? (signbit(x)&&signbit(y)?-0.0:0.0) : max(x,y));
    else if(f=="round") r=(isnan(x)||x==0.0||isinf(x))?x:(x>=-0.5 && x<0.0?-0.0:floor(x+0.5));
    else if(f=="sign") r=(isnan(x)||x==0.0)?x:(x<0.0?-1.0:1.0);
    else if(f=="cbrt") r=(isnan(x)||x==0.0)?x:(x<0.0?-pow(-x,1.0/3.0):pow(x,1.0/3.0));
    else if(f=="exp") r=exp(x);
    else if(f=="log") r=log(x);
    else if(f=="sin") r=sin(x);
    else if(f=="cos") r=cos(x);
    else if(f=="tan") r=tan(x);
    else if(f=="asin") r=asin(x);
    else if(f=="acos") r=acos(x);
    else if(f=="atan") r=atan(x);
    else if(f=="atan2") r=atan2(x,y);
    else if(f=="log2") r=log2(x);
    else if(f=="log10") r=log10(x);
    else if(f=="hypot") r=hypot(x,y);
    else if(f=="sinh") r=sinh(x);
    else if(f=="cosh") r=cosh(x);
    else if(f=="tanh") r=tanh(x);
    else if(f=="asinh") r=asinh(x);
    else if(f=="acosh") r=acosh(x);
    else if(f=="atanh") r=atanh(x);
    else if(f=="expm1") r=expm1(x);
    else if(f=="log1p") r=log1p(x);
    else throw invalid_argument("unsupported ECMAScript Math function: "+f);
    return Value::numberValue(r);
}

Value StateMachine::numericBinary(const Value& left,const Value& right,char op) const {
    const double a=scalarNumber(left),b=scalarNumber(right);
    double result=std::numeric_limits<double>::quiet_NaN();
    switch(op) {
    case '+':
        if(left.type==Value::Type::string || right.type==Value::Type::string) {
            const auto toText=[](const Value& v)->std::string {
                if(v.type==Value::Type::string) return v.text;
                if(v.type==Value::Type::undefined) return "undefined";
                if(v.type==Value::Type::null_value) return "null";
                if(v.type==Value::Type::boolean) return v.boolean?"true":"false";
                if(std::isnan(v.number)) return "NaN";
                if(std::isinf(v.number)) return std::signbit(v.number)?"-Infinity":"Infinity";
                if(v.number==0.0) return "0";
                std::ostringstream stream;stream.imbue(std::locale::classic());stream<<std::setprecision(15)<<v.number;return stream.str();
            };
            return Value::stringValue(toText(left)+toText(right));
        }
        result=a+b; break;
    case '-': result=a-b; break;
    case '*': result=a*b; break;
    case '/':
        if(b==0.0) result=(std::isnan(a)||a==0.0)?std::numeric_limits<double>::quiet_NaN():std::copysign(std::numeric_limits<double>::infinity(),a)*std::copysign(1.0,b);
        else result=a/b;
        break;
    case '%': result=(b==0.0 || std::isinf(a))?std::numeric_limits<double>::quiet_NaN():std::fmod(a,b); break;
    default: throw std::invalid_argument("unsupported numeric operator");
    }
    return Value::numberValue(result);
}
double StateMachine::requireNumber(const Value& value) const {
    if(value.type!=Value::Type::number) throw std::invalid_argument("numeric expression requires Number");
    return value.number;
}
Value StateMachine::stringIndex(const Value& source,const Value& index) const {
    if(source.type!=Value::Type::string || index.type!=Value::Type::number || !std::isfinite(index.number) || index.number<0 || index.number!=std::floor(index.number) || index.number>=static_cast<double>(source.utf16.size())) return Value::undefinedValue();
    return Value::codeUnitValue(source.utf16[static_cast<std::size_t>(index.number)]);
}
Value StateMachine::stringEvaluate(const Value& source,const std::string& method,const std::vector<Value>& args) const {
    if(source.type!=Value::Type::string) return Value::undefinedValue();
    const auto& text=source.utf16;
    const auto integer=[&](std::size_t index,long fallback)->long {
        if(index>=args.size()) return fallback;
        if(args[index].type!=Value::Type::number || !std::isfinite(args[index].number) || args[index].number>static_cast<double>(LONG_MAX) || args[index].number<static_cast<double>(LONG_MIN)) throw std::invalid_argument("string index requires finite Number");
        return static_cast<long>(args[index].number);
    };
    const auto clamp=[&](long x)->std::size_t {return x<0?0:static_cast<unsigned long>(x)>=text.size()?text.size():static_cast<std::size_t>(x);};
    if(method=="charAt" || method=="charCodeAt") {
        const long n=integer(0,0);
        if(n<0 || static_cast<unsigned long>(n)>=text.size()) return method=="charAt"?Value::stringValue(""):Value::numberValue(std::numeric_limits<double>::quiet_NaN());
        return method=="charAt"?Value::codeUnitValue(text[static_cast<std::size_t>(n)]):Value::numberValue(static_cast<double>(text[static_cast<std::size_t>(n)]));
    }
    if(method=="substring" || method=="slice" || method=="substr") {
        long start=integer(0,0), end=integer(1,LONG_MAX);
        std::size_t a,b;
        if(method=="substring") {a=clamp(start);b=end==LONG_MAX?text.size():clamp(end);if(a>b) std::swap(a,b);}
        else {a=start<0?static_cast<std::size_t>(std::max(0L,static_cast<long>(text.size())+start)):clamp(start);
            if(method=="substr") b=end==LONG_MAX?text.size():a+std::min(text.size()-a,static_cast<std::size_t>(std::max(0L,end)));
            else b=end==LONG_MAX?text.size():end<0?static_cast<std::size_t>(std::max(0L,static_cast<long>(text.size())+end)):clamp(end);}
        return fromUtf16(text.substr(a,b>a?b-a:0));
    }
    if(method=="indexOf" || method=="lastIndexOf" || method=="includes" || method=="startsWith" || method=="endsWith" || method=="concat") {
        if(args.empty() || args[0].type!=Value::Type::string) return Value::undefinedValue();
        const auto& pattern=args[0].utf16;
        if(method=="concat") return fromUtf16(text+pattern);
        const long start=integer(1,method=="lastIndexOf"?LONG_MAX:0);
        if(method=="startsWith") {const auto pos=clamp(start);return Value::booleanValue(pos<=text.size() && pattern.size()<=text.size()-pos && text.compare(pos,pattern.size(),pattern)==0);}
        if(method=="endsWith") {const auto end= args.size()>1?clamp(start):text.size();return Value::booleanValue(pattern.size()<=end && text.compare(end-pattern.size(),pattern.size(),pattern)==0);}
        const auto found=method=="lastIndexOf"?text.rfind(pattern,start==LONG_MAX?text.size():clamp(start)):text.find(pattern,clamp(start));
        return method=="includes"?Value::booleanValue(found!=std::u16string::npos):Value::numberValue(found==std::u16string::npos?-1.0:static_cast<double>(found));
    }
    if(method=="toUpperCase" || method=="toLowerCase" || method=="trim" || method=="trimStart" || method=="trimEnd" || method=="replace" || method=="replaceAll") {
        std::u16string result=text;
        if(method=="replace" || method=="replaceAll") {
            if(args.size()!=2 || args[0].type!=Value::Type::string || args[1].type!=Value::Type::string) return Value::undefinedValue();
            const auto& needle=args[0].utf16;const auto& replacement=args[1].utf16;
            if(needle.empty()) {if(method=="replace") result=replacement+result;else {result=replacement;for(char16_t c:text){result.push_back(c);result+=replacement;if(result.size()>64)return Value::undefinedValue();}}}
            else {std::size_t pos=0;while((pos=result.find(needle,pos))!=std::u16string::npos){if(result.size()-needle.size()+replacement.size()>64)return Value::undefinedValue();result.replace(pos,needle.size(),replacement);pos+=replacement.size();if(method=="replace")break;}}
        } else if(method=="toUpperCase" || method=="toLowerCase") {for(auto& c:result){if(method=="toUpperCase" && c>=u'a' && c<=u'z')c=static_cast<char16_t>(c-32);else if(method=="toLowerCase" && c>=u'A' && c<=u'Z')c=static_cast<char16_t>(c+32);}}
        else {const auto space=[](char16_t c){return c==u' '||c==u'\t'||c==u'\r'||c==u'\n'||c==0x00A0||c==0xFEFF;};std::size_t a=0,b=result.size();if(method!="trimEnd")while(a<b&&space(result[a]))++a;if(method!="trimStart")while(b>a&&space(result[b-1]))--b;result=result.substr(a,b-a);}
        return fromUtf16(result);
    }
    return Value::undefinedValue();
}
void StateMachine::initializeData(const std::string& name, const Value& value) { setValue(name,value); }
void StateMachine::setValue(const std::string& name, const Value& value) {values_[name]=value;}
bool StateMachine::hasValue(const std::string& name) const { return values_.find(name)!=values_.end(); }
Value StateMachine::getValue(const std::string& name) const {
    const auto it=values_.find(name);
    return it==values_.end() ? Value::undefinedValue() : it->second;
}
void StateMachine::copyValue(const std::string& destination, const std::string& source) {
    setValue(destination,getValue(source));
}
void StateMachine::setString(const std::string& name, const std::string& value) {setValue(name,Value::stringValue(value));}
std::string StateMachine::getString(const std::string& name) const {
    const Value v=getValue(name);
    return v.type==Value::Type::string ? v.text : std::string();
}
void StateMachine::setNumber(const std::string& name, double value) {setValue(name,Value::numberValue(value));}
double StateMachine::getNumber(const std::string& name) const {
    const Value v=getValue(name);
    return v.type==Value::Type::number ? v.number : 0.0;
}
std::string StateMachine::sendWithIdLocation(const std::string& event, std::chrono::milliseconds delay, const std::string& location) {
    const std::string id="escx-send-"+std::to_string(++next_send_id_);
    setString(location,id);
    send(event,delay,id);
    return id;
}
void StateMachine::cancel(const std::string& sendid) {
    if(sendid.empty()) return;
    scheduled_.erase(std::remove_if(scheduled_.begin(),scheduled_.end(),
        [&sendid](const Scheduled& item) {return item.sendid==sendid;}),scheduled_.end());
}
Status StateMachine::dispatch(const std::string& event) {
    if(!valid_) return Status::invalid_definition;
    external_.push_back(event);external_payloads_.emplace_back();external_metadata_.emplace_back();return process();
}
Status StateMachine::process() {
    std::size_t steps=0;
    while(!finished_) {
        const auto now=std::chrono::steady_clock::now();
        for(auto it=parent_scheduled_.begin();it!=parent_scheduled_.end();) {
            if(it->due<=now) { parent_event_callback_(it->event,Value::undefinedValue(),{}); it=parent_scheduled_.erase(it); }
            else ++it;
        }
        for(auto& inv:invocations_) if(inv.child && !inv.completed && inv.child->hasPendingTimers()) {
            if(inv.child->process()!=Status::processed) return Status::invalid_definition;
        }
        completeInvocations();
        for(auto it=scheduled_.begin();it!=scheduled_.end();) {
            if(it->due<=now) {external_.push_back(it->event);external_payloads_.push_back(it->payload.type==Value::Type::undefined ? std::vector<Value>{} : std::vector<Value>{it->payload}); EventMetadata meta; meta.origin=std::string("#_scxml_")+session_id_; meta.origintype="http://www.w3.org/TR/scxml/#SCXMLEventProcessor"; meta.sendid=it->sendid; external_metadata_.push_back(std::move(meta));it=scheduled_.erase(it);}
            else ++it;
        }
        if(internal_.empty() && external_.empty()) break;
        if(++steps>1024) return Status::step_limit;
        std::string event;
        current_event_payload_.clear();
        if(!internal_.empty()) {current_event_metadata_={};current_event_type_="internal";event=std::move(internal_.front());internal_.pop_front();}
        else {current_event_type_="external";event=std::move(external_.front());external_.pop_front();current_event_payload_=std::move(external_payloads_.front());external_payloads_.pop_front();current_event_metadata_=std::move(external_metadata_.front());external_metadata_.pop_front();}
        if(event=="error.execution" || event=="error.communication") current_event_type_="platform";
        current_event_=event;
        auto payload=pending_done_data_.find(event);
        // Completion events carry the identity of the invocation that finished.
        // Unlike an ordinary raised internal event, done.invoke metadata must
        // retain _event.invokeid even when the completion is queued internally.
        if(current_event_type_=="internal" && event.rfind("done.invoke.",0)==0) {
            const std::string id=event.substr(sizeof("done.invoke.")-1);
            for(const auto& inv:invocations_) if(inv.id==id && inv.completed) {
                current_event_metadata_.invokeid=id;
                break;
            }
        }
        current_event_data_=payload==pending_done_data_.end()?Value::undefinedValue():payload->second;
        if(payload==pending_done_data_.end() && current_event_payload_.size()==1) current_event_data_=current_event_payload_[0];
        if(payload!=pending_done_data_.end()) pending_done_data_.erase(payload);
        if(current_event_type_=="external") {
            for(auto& inv:invocations_) if(inv.child && !inv.completed && inv.autoforward && active_[inv.owner]) {
                if(inv.child->dispatchWithMetadata(event,current_event_data_,current_event_metadata_)!=Status::processed) return Status::invalid_definition;
            }
            // The parent must handle this external event before the child's
            // completion notification becomes selectable from the internal FIFO.
        }
        if(current_event_type_=="external" && !current_event_metadata_.invokeid.empty() && event.rfind("done.invoke.",0)!=0) {
            for(auto& inv:invocations_) if(inv.id==current_event_metadata_.invokeid && inv.finalize && active_[inv.owner]) {
                inv.finalize(*this,current_event_data_); break;
            }
        }
        transition(event);
        if(finished_) {
            for(std::size_t i=states_.size();i>0;--i)
                if(active_[i-1]) exit(static_cast<int>(i-1));
        }
        stabilize();startInvocations();
        if(exhausted_) return Status::step_limit;
    }
    current_event_.clear(); current_event_type_.clear(); current_event_data_=Value::undefinedValue();
    return valid_ ? Status::processed : Status::invalid_definition;
}
Value StateMachine::currentEventMetadataValue(const std::string& field) const {
    const std::string* value=nullptr;
    if(field=="origin") value=&current_event_metadata_.origin;
    else if(field=="origintype") value=&current_event_metadata_.origintype;
    else if(field=="sendid") value=&current_event_metadata_.sendid;
    else if(field=="invokeid") value=&current_event_metadata_.invokeid;
    return value && !value->empty() ? Value::stringValue(*value) : Value::undefinedValue();
}
Value StateMachine::currentEventInvokeId() const {
    return current_event_metadata_.invokeid.empty() ? Value::undefinedValue() : Value::stringValue(current_event_metadata_.invokeid);
}
Value StateMachine::currentEventData() const { return current_event_data_; }
Value StateMachine::currentEventDataAt(std::size_t index) const {
    return index<current_event_payload_.size()?current_event_payload_[index]:Value::undefinedValue();
}
bool StateMachine::isActive(const std::string& id) const {
    for(std::size_t i=0;i<states_.size();++i) if(states_[i].id==id) return active_[i];
    return false;
}
}


namespace escxml {
void StateMachine::addInvocation(int owner,const std::string& id,std::function<StateMachine(const StateMachine&)> factory,bool autoforward,const std::string& idlocation,std::function<void(StateMachine&,const Value&)> finalize) {
    invocations_.push_back({owner,id,std::move(factory),autoforward,idlocation,std::move(finalize),nullptr,false});
}
void StateMachine::completeInvocations() {
    if(!external_.empty()) return;
    for(auto& inv:invocations_) if(inv.child && !inv.completed && inv.child->isFinished()) {
        inv.completed=true;
        const std::string event="done.invoke."+inv.id;
        pending_done_data_[event]=inv.child->finalData();
        internal_.push_back(event);
    }
}
void StateMachine::startInvocations() {
    if(finished_) return;
    for(auto& inv:invocations_) if(active_[inv.owner] && !inv.child && !inv.completed) {
        if(!inv.idlocation.empty()) setString(inv.idlocation,inv.id);
        inv.child=std::make_unique<StateMachine>(inv.factory(*this));
        inv.child->parent_event_callback_=[this,&inv](const std::string& event,const Value& data,const EventMetadata& supplied) {
            EventMetadata meta=supplied;
            if(meta.origin.empty()) meta.origin=inv.child->sessionId();
            if(meta.origintype.empty()) meta.origintype="http://www.w3.org/TR/scxml/#SCXMLEventProcessor";
            if(meta.invokeid.empty()) meta.invokeid=inv.id;
            external_.push_back(event); external_payloads_.push_back({data}); external_metadata_.push_back(std::move(meta));
        };
        if(inv.child->initialize()!=Status::processed) { valid_=false; return; }
    }
    completeInvocations();
}
}
