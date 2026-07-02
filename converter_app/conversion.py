from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

import yaml


class ConversionError(Exception):
    """Raised when conversion fails due to invalid inputs or content."""


def detect_format(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return "json"
    if suffix in {".yml", ".yaml"}:
        return "yaml"
    if suffix == ".xml":
        return "xml"
    raise ConversionError(
        f"Nieobslugiwane rozszerzenie pliku: {suffix}. Dozwolone: .json, .yml, .yaml, .xml"
    )


def convert_file(input_path: str, output_path: str) -> None:
    source = Path(input_path)
    target = Path(output_path)

    if not source.exists():
        raise ConversionError(f"Plik wejsciowy nie istnieje: {source}")
    if source.is_dir():
        raise ConversionError(f"Sciezka wejsciowa wskazuje katalog, nie plik: {source}")

    source_fmt = detect_format(source)
    target_fmt = detect_format(target)

    data = read_data(source, source_fmt)
    write_data(data, target, target_fmt)


def read_data(path: Path, file_format: str) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            if file_format == "json":
                return json.load(handle)
            if file_format == "yaml":
                return yaml.safe_load(handle)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise ConversionError(f"Blad skladni w pliku {path}: {exc}") from exc
    except OSError as exc:
        raise ConversionError(f"Nie mozna odczytac pliku {path}: {exc}") from exc

    if file_format == "xml":
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            return {root.tag: _xml_to_object(root)}
        except ET.ParseError as exc:
            raise ConversionError(f"Blad skladni XML w pliku {path}: {exc}") from exc
        except OSError as exc:
            raise ConversionError(f"Nie mozna odczytac pliku {path}: {exc}") from exc

    raise ConversionError(f"Nieznany format: {file_format}")


def write_data(data: Any, path: Path, file_format: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if file_format == "json":
        try:
            with path.open("w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
            return
        except (TypeError, OSError) as exc:
            raise ConversionError(f"Nie mozna zapisac JSON do pliku {path}: {exc}") from exc

    if file_format == "yaml":
        try:
            with path.open("w", encoding="utf-8") as handle:
                yaml.safe_dump(data, handle, allow_unicode=True, sort_keys=False)
            return
        except (yaml.YAMLError, OSError) as exc:
            raise ConversionError(f"Nie mozna zapisac YAML do pliku {path}: {exc}") from exc

    if file_format == "xml":
        try:
            root = _object_to_xml_root(data)
            tree = ET.ElementTree(root)
            ET.indent(tree, space="  ")
            tree.write(path, encoding="utf-8", xml_declaration=True)
            return
        except (TypeError, ValueError, OSError) as exc:
            raise ConversionError(f"Nie mozna zapisac XML do pliku {path}: {exc}") from exc

    raise ConversionError(f"Nieznany format: {file_format}")


def _xml_to_object(element: ET.Element) -> Any:
    children = list(element)
    text = (element.text or "").strip()

    if not children and not element.attrib:
        if text == "":
            return None
        return _coerce_scalar(text)

    result: dict[str, Any] = {}

    if element.attrib:
        result["@attributes"] = dict(element.attrib)

    grouped: dict[str, list[Any]] = {}
    for child in children:
        grouped.setdefault(child.tag, []).append(_xml_to_object(child))

    for tag, values in grouped.items():
        result[tag] = values[0] if len(values) == 1 else values

    if text:
        result["#text"] = _coerce_scalar(text)

    return result


def _coerce_scalar(value: str) -> Any:
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered == "null":
        return None

    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def _object_to_xml_root(data: Any) -> ET.Element:
    if isinstance(data, dict) and len(data) == 1:
        root_name, root_value = next(iter(data.items()))
        root = ET.Element(str(root_name))
        _fill_xml_element(root, root_value)
        return root

    root = ET.Element("root")
    _fill_xml_element(root, data)
    return root


def _fill_xml_element(element: ET.Element, data: Any) -> None:
    if data is None:
        return

    if isinstance(data, (str, int, float, bool)):
        element.text = str(data)
        return

    if isinstance(data, list):
        for item in data:
            child = ET.SubElement(element, "item")
            _fill_xml_element(child, item)
        return

    if isinstance(data, dict):
        attributes = data.get("@attributes")
        if isinstance(attributes, dict):
            for key, value in attributes.items():
                element.set(str(key), str(value))

        text_value = data.get("#text")
        if text_value is not None:
            element.text = str(text_value)

        for key, value in data.items():
            if key in {"@attributes", "#text"}:
                continue
            if isinstance(value, list):
                for item in value:
                    child = ET.SubElement(element, str(key))
                    _fill_xml_element(child, item)
            else:
                child = ET.SubElement(element, str(key))
                _fill_xml_element(child, value)
        return

    raise TypeError(f"Nieobslugiwany typ danych dla XML: {type(data)!r}")
