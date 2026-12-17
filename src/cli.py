"""Command-line interface reading from stdin and writing XML to stdout."""

import sys
from src.parser import ConfigSyntaxError, parse_config
from src.xml_emitter import to_xml


def main() -> int:
    """Execute CLI translation pipeline."""
    source = sys.stdin.read()
    try:
        parsed = parse_config(source)
    except ConfigSyntaxError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(to_xml(parsed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())