import pytest
from escxml.expressions import parse_expression, array_numeric_literal

def test_signed_numeric_array_literals():
    tree = parse_expression('[-3, +2, -0.5, true]').tree
    assert [array_numeric_literal(n) for n in tree.elts] == [-3, 2, -0.5, True]

@pytest.mark.parametrize('expression', ['[-x]', '[-(1+2)]', '["bad"]'])
def test_nonliteral_array_items_rejected(expression):
    with pytest.raises(ValueError):
        parse_expression(expression)
