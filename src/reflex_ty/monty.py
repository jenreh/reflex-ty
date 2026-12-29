# Runs inside ty-extended's Monty sandbox: a Python subset, no imports.
# The SDK names are ambient there.
import typing

if typing.TYPE_CHECKING:
    from ty_extended.plugin_sdk import (
        class_patch,
        class_summary,
        descriptor_member,
        on_class_transform,
        on_project_index,
        project_index,
        type_expr,
    )

VARS = "reflex.vars."
SIMPLE = {
    "bool": VARS + "number.BooleanVar",
    "int": VARS + "number.NumberVar[int]",
    "float": VARS + "number.NumberVar[float]",
    "str": VARS + "sequence.StringVar[str]",
    "datetime.datetime": VARS + "datetime.DateTimeVar",
    "datetime.date": VARS + "datetime.DateVar",
}
CONTAINERS = {
    "list": (VARS + "sequence.ArrayVar", "list"),
    "tuple": (VARS + "sequence.ArrayVar", "tuple"),
    "set": (VARS + "set.SetVar", "set"),
    "frozenset": (VARS + "set.SetVar", "frozenset"),
    "dict": (VARS + "object.ObjectVar", "dict"),
}


def split_top(text: str, separator: str) -> list[str]:
    """Split at `separator`, ignoring separators inside brackets and quotes."""
    parts, depth, quote, current = [], 0, "", ""
    for char in text:
        if quote:
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        elif char == separator and depth == 0:
            parts.append(current.strip())
            current = ""
            continue
        current += char
    parts.append(current.strip())
    return parts


def head_and_args(text: str) -> tuple[str, str]:
    if not text.endswith("]") or "[" not in text:
        return text, ""
    head, _, rest = text.partition("[")
    return head, rest[:-1]


def short(head: str) -> str:
    for prefix in ("builtins.", "typing.", "typing_extensions.", "collections.abc."):
        if head.startswith(prefix):
            return head[len(prefix) :]
    return head


def members(annotation: str) -> list[str]:
    """The union members of an annotation, without None."""
    result = []
    for part in split_top(annotation, "|"):
        head, args = head_and_args(part)
        if short(head) == "Optional":
            result += members(args)
        elif short(head) == "Union":
            for item in split_top(args, ","):
                result += members(item)
        elif short(head) == "Annotated":
            result += members(split_top(args, ",")[0])
        elif part != "None":
            result.append(part)
    return result


def var_type(annotation: str, classes: dict) -> str:
    """What class access of a state var annotated `annotation` returns."""
    parts = members(annotation)
    fallback = VARS + "base.Var[" + annotation + "]"
    if not parts:
        return VARS + "base.Var[None]"
    if sorted(short(head_and_args(p)[0]) for p in parts) == ["float", "int"]:
        return SIMPLE["float"]
    if len(parts) != 1:
        return fallback
    head, args = head_and_args(parts[0])
    name = short(head)
    if name in SIMPLE:
        return SIMPLE[name]
    if name in ("List", "Dict", "Set", "Tuple", "FrozenSet"):
        name = name.lower()
    if name in ("Sequence", "Mapping"):
        name = "list" if name == "Sequence" else "dict"
    if name in CONTAINERS:
        var, container = CONTAINERS[name]
        return var + "[" + container + ("[" + args + "]" if args else "") + "]"
    if name == "Literal" and all(a[:1] in "'\"" for a in split_top(args, ",")):
        return SIMPLE["str"]
    # A class of the project: allow attribute access, except on enums.
    if classes.get(parts[0]) == "object":
        return VARS + "object.ObjectVar[" + parts[0] + "]"
    return fallback


def literal_annotation(field_summary: dict) -> str | None:
    """The type of an unannotated var, from its literal default."""
    value = field_summary.get("assigned-value", {}).get("value", {})
    return (
        value.get("kind")
        if value.get("kind") in ("bool", "int", "float", "str")
        else None
    )


def state_fields(request: dict) -> list:
    classes = (request.get("project-index") or {}).get("classes", {})
    patches = []
    for summary in class_summary(request).get("fields", []):
        name = summary["name"]
        annotation = summary.get("annotation", {}).get(
            "expression"
        ) or literal_annotation(summary)
        if name.startswith("_") or not annotation:
            continue
        if "-" in annotation and "Literal[" not in annotation:
            # A class from a folder such as `my-pkg/tests` is named by that path,
            # which generated code cannot import. Leave the var to ty.
            continue
        head = head_and_args(annotation)[0]
        if short(head) == "ClassVar" or head.split(".")[-1] == "Field":
            continue
        value = type_expr(annotation, mode="annotation")
        patches.append(
            descriptor_member(
                name,
                value,
                class_type=type_expr(var_type(annotation, classes), mode="annotation"),
                instance_set_type=value,
                mode="replace-existing",
            )
        )
    return patches


@on_project_index
def index(request: dict) -> dict:
    """Which of the project's classes are enums, whose vars have no attributes."""
    classes = {}
    for summary in request.get("classes", []):
        bases = [b.get("expression", "") for b in summary.get("bases", [])]
        is_enum = any(
            b.split(".")[-1].endswith(("Enum", "Choices", "Flag")) for b in bases
        )
        classes[summary["qualified-name"]] = "enum" if is_enum else "object"
    return project_index(plugin_index={"classes": classes})


@on_class_transform
def transform(request: dict) -> dict | None:
    patches = state_fields(request)
    return class_patch(class_members=patches) if patches else None
