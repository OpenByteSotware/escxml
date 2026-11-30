from pathlib import Path
from .base import Backend
from ..analyze import analyze

class CBackend(Backend):
    name="c"
    def emit(self,machine,output,options):
        analysis=analyze(machine); output=Path(output); output.mkdir(parents=True,exist_ok=True)
        stem=getattr(options,"name",None) or machine.name or "machine"
        safe="".join(c if c.isalnum() else "_" for c in stem)
        guard=(safe+"_ESCXML_MACHINE_H").upper()
        states="\n".join("    %s_STATE_%s = %d,"%(safe.upper(),"".join(c if c.isalnum() else "_" for c in s.id).upper(),s.index+1) for s in analysis.states)
        events="\n".join("    %s_EVENT_%d = %d, /* %s */"%(safe.upper(),i+1,i+1,e) for i,e in enumerate(analysis.events)) or "    %s_EVENT_NONE = 0,"%safe.upper()
        header='''#ifndef {guard}\n#define {guard}\n#include "StateMachine.h"\n#ifdef __cplusplus\nextern "C" {{\n#endif\ntypedef enum {safe}_StateId {{\n{states}\n}} {safe}_StateId;\ntypedef enum {safe}_EventId {{\n{events}\n}} {safe}_EventId;\ntypedef struct {safe}_Storage {{\n    ESCX_BYTE_T active_bits[{active}];\n    ESCX_BYTE_T completion_bits[{completion}];\n    ESCX_BYTE_T exit_buffer[{exits}];\n    ESCX_BYTE_T entry_buffer[{entries}];\n    ESCX_BYTE_T exit_seen[{active}];\n    ESCX_BYTE_T entry_seen[{active}];\n}} {safe}_Storage;\n/* Stage 82 emits analyzed IDs and exact storage sizing. Runtime table emission follows in Stage 83. */\n#ifdef __cplusplus\n}}\n#endif\n#endif\n'''.format(guard=guard,safe=safe,states=states,events=events,active=max(1,analysis.storage.active_bytes),completion=max(1,analysis.storage.completion_bytes),exits=max(1,analysis.storage.max_microstep_exits),entries=max(1,analysis.storage.max_microstep_entries))
        source='''#include "{safe}_machine.h"\n/* Generated from language-neutral ESCXML analysis IR. */\nconst ESCX_UINT16_T {safe}_state_count = {states}U;\nconst ESCX_UINT16_T {safe}_transition_count = {transitions}U;\n'''.format(safe=safe,states=analysis.storage.state_count,transitions=analysis.storage.transition_count)
        (output/(safe+"_machine.h")).write_text(header,encoding="ascii")
        (output/(safe+"_machine.c")).write_text(source,encoding="ascii")
