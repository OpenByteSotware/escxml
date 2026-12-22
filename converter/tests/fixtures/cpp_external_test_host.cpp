#include "StateMachine.hpp"
#include <stdexcept>
#include <string>
#include <vector>

// Explicit host behavior for the seven standalone regression fixtures only.
void registerEscxmlExternalFunctions(escxml::StateMachine& machine) {
    machine.setExternalFunction([](const std::string& name, const std::vector<escxml::Value>& a) -> escxml::Value {
        using V = escxml::Value;
        if (name == "ESCX_EXTV_add" && a.size() == 2)
            return V::numberValue(a[0].number + a[1].number);
        if (name == "ESCX_EXTV_multiply" && a.size() == 2)
            return V::numberValue(a[0].number * a[1].number);
        if (name == "ESCX_EXT_double" && a.size() == 1)
            return V::numberValue(a[0].number * 2);
        if (name == "ESCX_EXTV_both" && a.size() == 2)
            return V::booleanValue(a[0].truthy() && a[1].truthy());
        if (name == "ESCX_EXTV_device_name" && a.size() == 1)
            return V::stringValue(a[0].number == 7 ? "controller-A" : "unknown");
        if (name == "ESCX_EXTV_validate" && a.size() == 3)
            return V::booleanValue(a[0].truthy() && a[1].text == "door" && a[2].number == 3);
        if (name == "ESCX_EXTV_read_offset" && a.size() == 1)
            return V::numberValue(a[0].number + 42);
        throw std::runtime_error("Unknown external function or arity: " + name);
    });
}
