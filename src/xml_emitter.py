"""XML serializer for parsed configuration values."""

from typing import Any, List
import xml.etree.ElementTree as ET


def _build_element(parent: ET.Element, value: Any) -> ET.Element:
    """Append a parsed value as an XML child element."""
    if isinstance(value, int):
        node = ET.SubElement(parent, "number")
        node.text = str(value)
        return node
    if isinstance(value, dict):
        dict_node = ET.SubElement(parent, "dict")
        for key, val in value.items():
            entry_node = ET.SubElement(dict_node, "entry", {"name": key})
            _build_element(entry_node, val)
        return dict_node
    raise TypeError(f"Unsupported value type: {type(value).__name__}")


def to_xml(values: List[Any]) -> str:
    """Convert a list of parsed values into a pretty XML string."""
    root = ET.Element("config")
    for value in values:
        _build_element(root, value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode")