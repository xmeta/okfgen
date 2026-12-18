"""Conservative structural checks for OKF v0.3 Markdown bundles."""
from pathlib import Path
import yaml


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in result:
            raise yaml.constructor.ConstructorError(None, None, f"duplicate key: {key}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=True)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def validate_bundle(root: Path) -> list[tuple[str, str]]:
    root = root.resolve()
    if not root.is_dir():
        return [(str(root), "bundle directory not found")]
    findings = []
    for file in sorted(root.rglob("*.md")):
        relative = file.relative_to(root)
        if any(part.startswith(".") for part in relative.parts):
            continue
        if not file.resolve().is_relative_to(root):
            findings.append((str(relative), "symlink escapes bundle"))
            continue
        content = file.read_text(encoding="utf-8")
        lines = content.splitlines()
        has_frontmatter = bool(lines and lines[0] == "---")
        if has_frontmatter:
            try:
                end = lines.index("---", 1)
                data = yaml.load("\n".join(lines[1:end]), Loader=UniqueKeyLoader)
                if not isinstance(data, dict):
                    findings.append((str(relative), "frontmatter must be a mapping"))
            except (ValueError, yaml.YAMLError) as err:
                findings.append((str(relative), f"invalid YAML frontmatter: {err}"))
        if has_frontmatter and file.name == "log.md":
            findings.append((str(relative), "log.md must not have frontmatter"))
        if has_frontmatter and file.name == "index.md" and relative.parent != Path("."):
            findings.append((str(relative), "subdirectory index.md must not have frontmatter"))
    return findings
