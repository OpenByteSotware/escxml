from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from .diagnostics import SourceLocation

IR_SCHEMA = "escxml.scxml-ir"
IR_VERSION = 1

@dataclass
class Executable:
    kind: str
    attributes: Dict[str, str]
    text: str
    children: List["Executable"] = field(default_factory=list)
    location: Optional[SourceLocation] = None

@dataclass
class Transition:
    order: int
    events: List[str]
    condition: Optional[str]
    targets: List[str]
    transition_type: str
    executable: List[Executable]
    location: SourceLocation

@dataclass
class Initial:
    transition: Transition
    location: SourceLocation

@dataclass
class Invoke:
    id: str
    src: str
    autoforward: bool
    location: SourceLocation
    inline_xml: str = ""
    idlocation: str = ""
    namelist: str = ""
    params: list = field(default_factory=list)
    finalize: list = field(default_factory=list)
@dataclass
class State:
    id: str
    generated_id: bool
    kind: str
    order: int
    depth: int
    parent: Optional[str]
    initial: List[str]
    history_type: Optional[str]
    states: List["State"]
    transitions: List[Transition]
    onentry: List[Executable]
    onexit: List[Executable]
    initial_transition: Optional[Initial]
    done_data_expression: Optional[str]
    invokes: List[Invoke]
    location: SourceLocation

@dataclass
class DataItem:
    id: str
    expression: Optional[str]
    location: SourceLocation
    owner_state: Optional[str] = None

@dataclass
class Machine:
    name: Optional[str]
    version: str
    namespace: str
    datamodel: Optional[str]
    binding: str
    initial: List[str]
    states: List[State]
    source: str
    ids: Dict[str, SourceLocation]
    data: List[DataItem] = field(default_factory=list)
    schema: str = IR_SCHEMA
    ir_version: int = IR_VERSION

    def to_dict(self):
        def convert(value):
            if isinstance(value, SourceLocation):
                return value.to_dict()
            if hasattr(value, "__dataclass_fields__"):
                return {k: convert(v) for k, v in asdict(value).items()}
            if isinstance(value, list):
                return [convert(v) for v in value]
            if isinstance(value, dict):
                return {k: convert(v) for k, v in value.items()}
            return value
        result = convert(self)
        result["ids"] = {key: convert(self.ids[key]) for key in sorted(self.ids)}
        return result

@dataclass
class AnalyzedState:
    index: int
    id: str
    kind: str
    parent_index: Optional[int]
    depth: int
    document_order: int
    child_indices: List[int]
    initial_indices: List[int]

@dataclass
class AnalyzedTransition:
    index: int
    source_index: int
    target_indices: List[int]
    events: List[str]
    condition: Optional[str]
    declared_type: str
    effective_type: str
    domain_index: Optional[int]
    exit_indices: List[int]
    entry_indices: List[int]
    document_order: int

@dataclass
class StorageRequirements:
    state_count: int
    event_count: int
    transition_count: int
    active_bytes: int
    completion_bytes: int
    max_active_atomic_states: int
    max_microstep_exits: int
    max_microstep_entries: int
    history_slot_count: int
    history_bytes_per_slot: int

@dataclass
class AnalyzedMachine:
    machine: Machine
    states: List[AnalyzedState]
    transitions: List[AnalyzedTransition]
    events: List[str]
    conflict_rows: List[List[int]]
    preemption_rows: List[List[int]]
    storage: StorageRequirements

    def to_dict(self):
        def cv(value):
            if isinstance(value, SourceLocation): return value.to_dict()
            if hasattr(value, "to_dict") and value is not self: return value.to_dict()
            if hasattr(value, "__dataclass_fields__"):
                return {k: cv(getattr(value, k)) for k in value.__dataclass_fields__}
            if isinstance(value, list): return [cv(v) for v in value]
            if isinstance(value, dict): return {k: cv(v) for k, v in value.items()}
            return value
        return {"schema": "escxml.scxml-analysis", "analysis_version": 1,
                "machine": self.machine.to_dict(), "states": cv(self.states),
                "transitions": cv(self.transitions), "events": list(self.events),
                "conflict_rows": cv(self.conflict_rows), "preemption_rows": cv(self.preemption_rows),
                "storage": cv(self.storage)}
