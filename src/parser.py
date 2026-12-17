"""Parser for the educational configuration language using Lark."""

from typing import Any, Dict, List, Tuple
from lark import Lark, Transformer, UnexpectedInput, v_args

GRAMMAR = r"""
    start: statement*

    ?statement: const_decl
              | value

    const_decl: "const" NAME "=" value ";"

    ?value: NUMBER        -> number
          | dict_obj      
          | const_eval    

    dict_obj: "{" entry* "}"
    entry: NAME "->" value "."

    const_eval: "^" "(" NAME ")"

    NAME: /[a-zA-Z][a-zA-Z0-9]*/
    NUMBER: /[+-]?([1-9][0-9]*|0)/
    COMMENT: /%[^\n]*/

    %ignore COMMENT
    %ignore /[ \t\r\n]+/
"""


class ConfigSyntaxError(Exception):
    """Raised when input cannot be parsed or evaluated."""


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Transforms Lark parse tree into Python objects and resolves consts."""

    def __init__(self) -> None:
        """Initialize constant storage."""
        super().__init__()
        self.constants: Dict[str, Any] = {}

    def number(self, token: Any) -> int:
        """Convert NUMBER token to int."""
        return int(str(token))

    def entry(self, name: Any, val: Any) -> Tuple[str, Any]:
        """Convert a dictionary entry to a key-value tuple."""
        return (str(name), val)

    def dict_obj(self, *entries: Tuple[str, Any]) -> Dict[str, Any]:
        """Build a dictionary from entry tuples."""
        result: Dict[str, Any] = {}
        for key, val in entries:
            result[key] = val
        return result

    def const_decl(self, name: Any, val: Any) -> None:
        """Store a compile-time constant declaration."""
        self.constants[str(name)] = val
        return None

    def const_eval(self, name: Any) -> Any:
        """Evaluate a previously declared constant by name."""
        key = str(name)
        if key not in self.constants:
            raise ConfigSyntaxError(f"Undefined constant: {key}")
        return self.constants[key]

    def start(self, *items: Any) -> List[Any]:
        """Filter out constant declarations, keeping top-level values."""
        return [item for item in items if item is not None]


def parse_config(source: str) -> List[Any]:
    """Parse configuration source text into a list of values."""
    parser = Lark(GRAMMAR, parser="lalr", transformer=ConfigTransformer())
    try:
        return parser.parse(source)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(f"Syntax error: {exc}") from exc
    except ConfigSyntaxError:
        raise