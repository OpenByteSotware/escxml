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
    location: SourceLocation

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
