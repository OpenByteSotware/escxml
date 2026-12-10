import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from escxml.function_lowering import parse_event_serializer, FIELDS

class Test230aFunctionRecognition(unittest.TestCase):
    def test_official_parent_and_child(self):
        root = ET.parse(Path(__file__).resolve().parents[2] / 'conformance/w3c/mandatory/ManualAsAuto/test230a.scxml').getroot()
        items = [x for x in root.iter() if x.tag.endswith('}data') and x.get('id') == 'GetEventData']
        self.assertEqual(len(items), 2)
        for item in items:
            result = parse_event_serializer('GetEventData', item.text)
            self.assertEqual(result.fields, FIELDS)
            self.assertEqual(result.separator, ';')
    def test_rejects_unbounded_statement(self):
        with self.assertRaises(ValueError):
            parse_event_serializer('f', 'function(ev) { var t=[]; while(true){} return t.join(";"); }')
    def test_rejects_mismatched_label(self):
        with self.assertRaises(ValueError):
            parse_event_serializer('f', 'function(ev) { var t=[]; t.push("name="+ev.data); return t.join(";"); }')

if __name__ == '__main__':
    unittest.main()
