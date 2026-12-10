import unittest
from pathlib import Path
from escxml.parser import parse_file, parse_text
from escxml.function_lowering import parse_event_serializer

class Test230aDatamodelBody(unittest.TestCase):
    def test_function_bodies_preserved(self):
        source = Path(__file__).resolve().parents[2] / 'test230a.scxml'
        machine = parse_file(source)
        functions = [item for item in machine.data if item.id == 'GetEventData']
        for state in machine.states:
            for invoke in state.invokes:
                child = parse_text(invoke.inline_xml, str(source))
                functions.extend(item for item in child.data if item.id == 'GetEventData')
        self.assertEqual(len(functions), 2)
        for item in functions:
            self.assertEqual(parse_event_serializer(item.id, item.expression).fields,
                             ('name','type','sendid','origin','origintype','invokeid','data'))

if __name__ == '__main__': unittest.main()
