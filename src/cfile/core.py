"""
cfile core
"""
from __future__ import annotations
from collections.abc import Mapping, Sequence as PySequence
from typing import Any, Literal


class Element:
    """
    A code element, for example an expression
    """


AttributeSyntax = Literal["portable", "gcc", "c23"]


class Attribute(Element):
    """
    A C23 standard attribute (``[[...]]``) or GCC/Clang attribute (``__attribute__((...))``).

    When ``syntax="portable"``, renders as C23 ``[[...]]`` when
    :attr:`~cfile.style.StyleOptions.standard` is :attr:`~cfile.style.CStd.C23` or later,
    and as GCC/Clang ``__attribute__((...))`` for earlier C standards.

    Args:
        name: Attribute name (C23 name for ``"portable"`` / ``"c23"``, or GCC name for ``"gcc"``).
        args: Optional sequence of attribute arguments (``str``, ``int``, or :class:`Element`,
            such as :class:`StringLiteral`).
        syntax: Rendering mode: ``"portable"``, ``"gcc"``, or ``"c23"`` (defaults to ``"gcc"``).
        gcc_name: Optional alternate GCC attribute name used when ``syntax="portable"`` and
            rendering for pre-C23 standards (e.g. ``"warn_unused_result"`` for ``"nodiscard"``).
        gcc_args: Optional alternate argument list used when ``syntax="portable"`` and
            rendering for pre-C23 standards (e.g. ``[]`` for ``warn_unused_result``).
    """
    def __init__(
        self,
        name: str,
        args: PySequence[Any] | None = None,
        *,
        syntax: AttributeSyntax = "gcc",
        gcc_name: str | None = None,
        gcc_args: PySequence[Any] | None = None,
    ) -> None:
        if not name:
            raise ValueError("Attribute name must be non-empty")
        if syntax not in ("portable", "gcc", "c23"):
            raise ValueError(f"Invalid attribute syntax: {syntax!r}")
        self.name = name
        self.syntax: AttributeSyntax = syntax
        self.gcc_name = gcc_name
        self.args: list[Any] = list(args) if args is not None else []
        self.gcc_args: list[Any] | None = list(gcc_args) if gcc_args is not None else None


AttributeInput = Attribute | PySequence[Attribute] | None


def _normalize_attributes(attributes: AttributeInput) -> list[Attribute]:
    if attributes is None:
        return []
    if isinstance(attributes, Attribute):
        return [attributes]
    if isinstance(attributes, PySequence) and not isinstance(attributes, (str, bytes)):
        result: list[Attribute] = []
        for item in attributes:
            if not isinstance(item, Attribute):
                raise TypeError(f'attributes: Expected "Attribute", got {str(type(item))}')
            result.append(item)
        return result
    raise TypeError(f'attributes: Expected "Attribute" or Sequence[Attribute], got {str(type(attributes))}')


class Directive(Element):
    """
    Preprocessor directive base class.

    Args:
        text: Directive text following ``#`` (e.g. ``"pragma once"``).
    """
    def __init__(self, text: str) -> None:
        self.text = text


class IncludeDirective(Directive):
    """
    Preprocessor ``#include`` directive.

    Args:
        path_to_file: Header file path to include.
        sys: When ``True``, wraps the path in ``<...>``; when ``False``, wraps it in ``"..."``.
    """
    def __init__(self, path_to_file: str, sys: bool = False) -> None:
        self.path_to_file = path_to_file
        self.sys = sys
        target = f"<{path_to_file}>" if sys else f'"{path_to_file}"'
        super().__init__(f"include {target}")


class IncludeNextDirective(Directive):
    """
    Preprocessor ``#include_next`` directive (GCC/Clang extension).

    Args:
        path_to_file: Header file path to include.
        sys: When ``True``, wraps the path in ``<...>``; when ``False``, wraps it in ``"..."``.
    """
    def __init__(self, path_to_file: str, sys: bool = False) -> None:
        self.path_to_file = path_to_file
        self.sys = sys
        target = f"<{path_to_file}>" if sys else f'"{path_to_file}"'
        super().__init__(f"include_next {target}")


class EmbedDirective(Directive):
    """
    Preprocessor ``#embed`` directive (C23).

    Args:
        path_to_file: Resource file path to embed.
        sys: When ``True``, wraps the path in ``<...>``; when ``False``, wraps it in ``"..."``.
        params: Optional embed parameter string or list of parameter strings
            (e.g. ``"limit(256)"`` or ``["limit(256)", "if_empty(0)"]``).
    """
    def __init__(self,
                 path_to_file: str,
                 sys: bool = False,
                 params: str | PySequence[str] | None = None) -> None:
        self.path_to_file = path_to_file
        self.sys = sys
        self.params = params
        target = f"<{path_to_file}>" if sys else f'"{path_to_file}"'
        if params is None:
            text = f"embed {target}"
        elif isinstance(params, str):
            text = f"embed {target} {params}"
        elif isinstance(params, PySequence):
            text = f"embed {target} {' '.join(params)}"
        else:
            raise ValueError(f"Unsupported type of params: {str(type(params))}")
        super().__init__(text)


class DefineDirective(Directive):
    """
    Preprocessor ``#define`` directive.

    Args:
        left: Macro identifier or function-like macro signature.
        right: Optional macro expansion value (single-line value, ``\\n``-delimited
            string, sequence of lines for multi-line ``\\`` continuations, or a
            :class:`Element` such as :class:`FunctionCall` or :class:`DoWhileStatement`).
        params: Optional parameter name or sequence of parameter names for a function-like
            macro (rendered as ``left(p1, p2)`` with no space before ``(``).
    """
    def __init__(self,
                 left: str,
                 right: str | int | float | PySequence[str] | Element | None = None,
                 params: PySequence[str] | str | None = None) -> None:
        self.left = left
        if params is None:
            self.params: list[str] | None = None
        elif isinstance(params, str):
            self.params = [params]
        elif isinstance(params, PySequence):
            self.params = [str(param) for param in params]
        else:
            raise TypeError(f'params: Invalid type, expected "str" | Sequence[str] | None, got {str(type(params))}')
        self.signature = f"{self.left}({', '.join(self.params)})" if self.params is not None else self.left
        self.right: str | None = None
        self.right_lines: list[str] | None = None
        self.right_elem: Element | None = None
        if right is None:
            super().__init__(f"define {self.signature}")
        elif isinstance(right, Element):
            self.right_elem = right
            super().__init__(f"define {self.signature}")
        elif isinstance(right, (int, float)):
            self.right = str(right)
            self.right_lines = [self.right]
            super().__init__(f"define {self.signature} {self.right}")
        elif isinstance(right, str):
            lines = right.splitlines() if "\n" in right else [right]
            self.right = right
            self.right_lines = lines
            super().__init__(f"define {self.signature} {lines[0]}")
        elif isinstance(right, PySequence):
            lines = [str(line) for line in right]
            if len(lines) == 0:
                super().__init__(f"define {self.signature}")
            else:
                self.right = "\n".join(lines)
                self.right_lines = lines
                super().__init__(f"define {self.signature} {lines[0]}")
        else:
            raise TypeError(f'right: Unsupported type {str(type(right))}')


class UndefDirective(Directive):
    """
    Preprocessor ``#undef`` directive.

    Args:
        identifier: Macro identifier to undefine.
    """
    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(f"undef {identifier}")


class IfDirective(Directive):
    """
    Preprocessor ``#if`` conditional directive.

    Args:
        expression: Constant preprocessor expression to evaluate.
    """
    def __init__(self, expression: str) -> None:
        self.expression = expression
        super().__init__(f"if {expression}")


class IfdefDirective(Directive):
    """
    Preprocessor ``#ifdef`` conditional directive.

    Args:
        identifier: Macro identifier to test.
    """
    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(f"ifdef {identifier}")


class IfndefDirective(Directive):
    """
    Preprocessor ``#ifndef`` conditional directive.

    Args:
        identifier: Macro identifier to test.
    """
    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(f"ifndef {identifier}")


class ElifDirective(Directive):
    """
    Preprocessor ``#elif`` conditional directive.

    Args:
        expression: Constant preprocessor expression to evaluate.
    """
    def __init__(self, expression: str) -> None:
        self.expression = expression
        super().__init__(f"elif {expression}")


class ElifdefDirective(Directive):
    """
    Preprocessor ``#elifdef`` conditional directive (C23).

    Args:
        identifier: Macro identifier to test.
    """
    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(f"elifdef {identifier}")


class ElifndefDirective(Directive):
    """
    Preprocessor ``#elifndef`` conditional directive (C23).

    Args:
        identifier: Macro identifier to test.
    """
    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(f"elifndef {identifier}")


class ElseDirective(Directive):
    """
    Preprocessor ``#else`` conditional directive.
    """
    def __init__(self) -> None:
        super().__init__("else")


class EndifDirective(Directive):
    """
    Preprocessor ``#endif`` conditional directive.
    """
    def __init__(self) -> None:
        super().__init__("endif")


class LineDirective(Directive):
    """
    Preprocessor ``#line`` directive.

    Args:
        line_number: Line number to set.
        filename: Optional source filename string.
    """
    def __init__(self, line_number: int | str, filename: str | None = None) -> None:
        self.line_number = line_number
        self.filename = filename
        if filename is not None:
            super().__init__(f'line {line_number} "{filename}"')
        else:
            super().__init__(f"line {line_number}")


class ErrorDirective(Directive):
    """
    Preprocessor ``#error`` diagnostic directive.

    Args:
        message: Optional diagnostic error message text.
    """
    def __init__(self, message: str = "") -> None:
        self.message = message
        super().__init__(f"error {message}" if message else "error")


class WarningDirective(Directive):
    """
    Preprocessor ``#warning`` diagnostic directive (C23 and compiler extension).

    Args:
        message: Optional diagnostic warning message text.
    """
    def __init__(self, message: str = "") -> None:
        self.message = message
        super().__init__(f"warning {message}" if message else "warning")


class PragmaDirective(Directive):
    """
    Preprocessor ``#pragma`` directive.

    Args:
        tokens: Pragma tokens following ``#pragma``.
    """
    def __init__(self, tokens: str = "") -> None:
        self.tokens = tokens
        super().__init__(f"pragma {tokens}" if tokens else "pragma")


class Extern(Element):
    """
    Extern linkage specification (e.g. ``extern "C"`` or ``extern "C" { ... }``).

    Args:
        language: Language linkage string (such as ``"C"``).
        body: Optional :class:`Sequence` of elements inside an ``extern "<language>" { ... }`` block.
    """
    def __init__(self, language: str, body: Sequence | None = None) -> None:
        self.language = language
        if body is not None and not isinstance(body, Sequence):
            raise TypeError(f"Expected Sequence for Extern body, got {str(type(body))}")
        self.body = body


class ExternCGuard(Element):
    """
    C/C++-compatible ``#ifdef __cplusplus`` / ``extern "C"`` header guard block.

    Because this is an :class:`Element` (not a :class:`Sequence`), nesting it inside
    a :class:`Sequence` or :meth:`~cfile.factory.CFactory.header_guard` renders flat
    without adding compound-statement braces.

    Args:
        body: Optional :class:`Sequence` or sequence of elements inside the guard.
    """
    def __init__(self, body: Sequence | PySequence[Any] | None = None) -> None:
        if body is None:
            self.body = Sequence()
        elif isinstance(body, Sequence):
            self.body = body
        elif isinstance(body, PySequence) and not isinstance(body, str):
            self.body = Sequence(list(body))
        else:
            self.body = Sequence(body)


class Comment(Element):
    """
    Comment base class.

    Args:
        text: Comment text as a string or sequence of strings.
        padding: Number of spaces before the comment border (``//`` or ``/*``).
            In relative mode (``absolute=False``), specifies the number of spaces
            between a preceding element on the same line and the comment border.
            In absolute mode (``absolute=True``), specifies the number of characters
            from the start of the line before the comment border.
        margin: Number of spaces between the comment border and the comment text.
        absolute: When ``True``, ``padding`` is measured from the start of the line
            rather than from the end of the preceding element.
    """
    def __init__(self,
                 text: str | PySequence[str],
                 padding: int = 1,
                 margin: int = 1,
                 absolute: bool = False) -> None:
        self.text = text
        self.padding = padding
        self.margin = margin
        self.absolute = absolute


class BlockComment(Comment):
    """
    Block comment (``/* ... */``).

    Args:
        text: Comment text as a string or sequence of strings.
        padding: Number of spaces before ``/*`` (measured from the preceding element
            when ``absolute=False``, or in characters from the start of the line when
            ``absolute=True``).
        margin: Number of spaces inside ``/*`` and ``*/`` when ``width == 0``.
        absolute: When ``True``, ``padding`` is measured from the start of the line.
        width: When ``> 0``, sets the number of asterisks used on the opening and closing lines
            and places ``text`` on the lines in between (ignoring ``margin``).
        line_start: Prefix placed at the beginning of each inner line when ``width > 0``.
    """
    def __init__(self,
                 text: str | PySequence[str],
                 padding: int = 1,
                 margin: int = 1,
                 absolute: bool = False,
                 width: int = 0,
                 line_start: str = "") -> None:
        super().__init__(text, padding=padding, margin=margin, absolute=absolute)
        self.width = width
        self.line_start = line_start


class LineComment(Comment):
    """
    Single-line or multi-line ``//`` comment.
    """


class Whitespace(Element):
    """
    Whitespace
    """
    def __init__(self, width: int) -> None:
        self.width = width


class Blank(Whitespace):
    """
    Blank line
    """
    def __init__(self) -> None:
        super().__init__(0)


class Line(Element):
    """
    Adds a newline once all inner parts have been written
    """
    def __init__(self, parts: str | Element | PySequence[Any]) -> None:
        if isinstance(parts, (str, Element)):
            self.parts = [parts]
        elif isinstance(parts, PySequence):
            self.parts = list(parts)
        else:
            raise TypeError("Invalid type:" + str(type(parts)))


ArrayDim = int | str | None
ArraySpec = int | str | PySequence[ArrayDim] | None
CommentInput = str | Comment | None


def _normalize_comment(comment: CommentInput) -> Comment | None:
    if comment is None:
        return None
    if isinstance(comment, Comment):
        return comment
    if isinstance(comment, str):
        return LineComment(comment)
    raise TypeError(f'comment: Expected "str" | "Comment" | None, got {str(type(comment))}')


def _normalize_pointer(pointer: bool | int) -> int:
    if isinstance(pointer, bool):
        return 1 if pointer else 0
    if isinstance(pointer, int):
        if pointer < 0:
            raise ValueError(f"pointer depth must be >= 0, got {pointer}")
        return pointer
    raise TypeError(f'pointer: Invalid type, expected "bool" | "int", got {str(type(pointer))}')


def _validate_array_spec(array: ArraySpec) -> ArraySpec:
    if array is None:
        return None
    if isinstance(array, bool):
        raise TypeError('array: Invalid type "bool"')
    if isinstance(array, (int, str)):
        return array
    if isinstance(array, PySequence):
        for dim in array:
            if isinstance(dim, bool) or not (dim is None or isinstance(dim, (int, str))):
                raise TypeError(f'array dimension: Invalid type {str(type(dim))}')
        return array
    raise TypeError(f'array: Invalid type {str(type(array))}')


def _validate_bit_width(bit_width: int | None, pointer: int, array: ArraySpec) -> int | None:
    if bit_width is None:
        return None
    if isinstance(bit_width, bool) or not isinstance(bit_width, int):
        raise TypeError(f'bit_width: Expected "int", got {str(type(bit_width))}')
    if bit_width < 0:
        raise ValueError(f"bit_width must be >= 0, got {bit_width}")
    if pointer:
        raise ValueError("bit_width cannot be combined with pointer")
    if array is not None:
        raise ValueError("bit_width cannot be combined with array")
    return bit_width


def _is_pointer_data_type(data_type: "DataType | Declaration | str | None") -> bool:
    if isinstance(data_type, Type):
        return data_type.pointer > 0 or _is_pointer_data_type(data_type.base_type)
    if isinstance(data_type, TypeDef):
        return data_type.pointer > 0 or _is_pointer_data_type(data_type.base_type)
    return False


def _validate_restrict(restrict: bool, pointer: int, data_type: "DataType | Declaration | str | None") -> bool:
    if restrict and not (pointer > 0 or _is_pointer_data_type(data_type)):
        raise ValueError("restrict qualifier is only valid on pointer types")
    return restrict


class DataType(Element):
    """
    Base class for all data types
    """
    def __init__(self, name: str | None) -> None:
        self.name = name


class Type(DataType):
    """
    Data type
    """
    def __init__(self,
                 base_type: str | DataType,
                 *,
                 const: bool = False,
                 pointer: bool | int = False,
                 volatile: bool = False,
                 array: ArraySpec = None,  # Only used for typedefs to other array types
                 restrict: bool = False,
                 atomic: bool = False) -> None:
        super().__init__(None)
        if isinstance(base_type, FunctionPointer):
            raise TypeError("Type cannot wrap FunctionPointer; pass FunctionPointer directly")
        if not isinstance(base_type, (str, DataType)):
            raise TypeError(f'base_type: Expected "str" | "DataType", got {str(type(base_type))}')
        self.base_type: str | DataType = base_type
        self.const = const
        self.volatile = volatile
        self.pointer: int = _normalize_pointer(pointer)
        self.restrict: bool = _validate_restrict(restrict, self.pointer, base_type)
        self.atomic = atomic
        self.array: ArraySpec = _validate_array_spec(array)

    def qualifier(self, name: str) -> bool:
        """
        Returns the status of named qualifier
        """
        if name == "const":
            return self.const
        if name == "volatile":
            return self.volatile
        if name in ("_Atomic", "atomic"):
            return self.atomic
        if name == "restrict":
            return self.restrict
        else:
            raise KeyError(name)


class FunctionPointer(DataType):
    """
    A C function pointer type or named declarator (e.g. ``void (*handler)(void* ctx)``).

    Args:
        name: Optional identifier name (may be ``None`` when used as an anonymous type
            inside a :class:`TypeDef`, :class:`Variable`, :class:`StructMember`, or
            :class:`UnionMember`).
        return_type: Return data type name or :class:`DataType` (defaults to ``"void"``).
        params: Optional single parameter or list of :class:`Variable` / :class:`FunctionPointer`
            parameters.
        const: When ``True``, qualifies the function pointer itself as ``(* const ...)``.
        volatile: When ``True``, qualifies the function pointer itself as ``(* volatile ...)``.
        array: Optional array specification (e.g. ``void (*handlers[4])(void)``).
        variadic: When ``True``, appends ``...`` to the parameter list.
    """
    def __init__(self,
                 name: str | None = None,
                 return_type: str | DataType | None = None,
                 *,
                 params: "Variable | FunctionPointer | PySequence[Variable | FunctionPointer] | None" = None,
                 const: bool = False,
                 volatile: bool = False,
                 array: ArraySpec = None,
                 variadic: bool = False) -> None:
        super().__init__(name)
        self.const = const
        self.volatile = volatile
        self.array: ArraySpec = _validate_array_spec(array)
        self.variadic = variadic
        if isinstance(return_type, DataType):
            self.return_type: DataType = return_type
        elif isinstance(return_type, str):
            self.return_type = Type(return_type)
        elif return_type is None:
            self.return_type = Type("void")
        else:
            raise TypeError(str(type(return_type)))
        self.params: list[Variable | FunctionPointer] = []
        if params is not None:
            if isinstance(params, (Variable, FunctionPointer)):
                self.append(params)
            elif isinstance(params, PySequence) and not isinstance(params, str):
                for param in params:
                    self.append(param)
            else:
                raise TypeError(f"Expected Variable, FunctionPointer, or sequence for params, got {str(type(params))}")

    def append(self, param: "Variable | FunctionPointer") -> "FunctionPointer":
        """
        Adds a new parameter to the function pointer signature.
        """
        if not isinstance(param, (Variable, FunctionPointer)):
            raise TypeError("Expected Variable or FunctionPointer object")
        self.params.append(param)
        return self

    def make_param(self,
                   name: str,
                   data_type: str | DataType,
                   *,
                   const: bool = False,
                   pointer: bool | int = False,
                   array: ArraySpec = None,
                   volatile: bool = False,
                   restrict: bool = False,
                   atomic: bool = False,
                   register: bool = False,
                   attributes: AttributeInput = None) -> "FunctionPointer":
        """
        Creates a new :class:`Variable` from arguments and appends it as a parameter.
        """
        param = Variable(
            name,
            data_type,
            const=const,
            pointer=pointer,
            array=array,
            volatile=volatile,
            restrict=restrict,
            atomic=atomic,
            register=register,
            attributes=attributes,
        )
        return self.append(param)

    def __str__(self) -> str:
        return self.name or ""


def _wrap_anonymous_data_type(data_type: DataType) -> DataType | Declaration:
    if isinstance(data_type, (Struct, Union, Enum)) and data_type.name is None:
        return Declaration(data_type)
    return data_type


class StructMember(Element):
    """
    A member field of a C ``struct``.

    Similar to :class:`Variable`, but does not support storage class specifiers
    such as ``static`` or ``extern``.

    Args:
        name: Field identifier name.
        data_type: Field data type name, :class:`DataType`, or inline struct/union
            :class:`Declaration`.
        const: When ``True``, qualifies the pointer (``* const``) if ``pointer`` is set,
            or qualifies the value type (``const T``) when ``not pointer``.
        pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer
            (or multi-level pointer) to ``data_type``.
        array: Optional array dimension specification (``int``, ``str``, or list/tuple of dimensions).
        volatile: When ``True``, qualifies the pointer (``* volatile``) if ``pointer`` is set,
            or qualifies the value type (``volatile T``) when ``not pointer``.
        bit_width: Optional bit-field width (emits ``name : <bit_width>``).
        comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
        restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
        atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
        attributes: Optional :class:`Attribute` or sequence of attributes applied to the member.
    """
    def __init__(self,
                 name: str,
                 data_type: DataType | str | Declaration,
                 *,
                 const: bool = False,
                 pointer: bool | int = False,
                 array: ArraySpec = None,
                 volatile: bool = False,
                 bit_width: int | None = None,
                 comment: CommentInput = None,
                 restrict: bool = False,
                 atomic: bool = False,
                 attributes: AttributeInput = None) -> None:
        self.name = name
        self.const = const
        self.volatile = volatile
        self.atomic = atomic
        self.pointer: int = _normalize_pointer(pointer)
        self.array: ArraySpec = _validate_array_spec(array)
        self.bit_width: int | None = _validate_bit_width(bit_width, self.pointer, self.array)
        self.comment: Comment | None = _normalize_comment(comment)
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.data_type: DataType | Declaration
        if isinstance(data_type, DataType):
            self.data_type = _wrap_anonymous_data_type(data_type)
        elif isinstance(data_type, str):
            self.data_type = Type(data_type)
        elif isinstance(data_type, Declaration):
            if not isinstance(data_type.element, DataType):
                raise TypeError(f"data_type: Declaration must declare a DataType, not {str(type(data_type.element))}")
            self.data_type = data_type
        else:
            raise TypeError(str(type(data_type)))
        self.restrict: bool = _validate_restrict(restrict, self.pointer, self.data_type)

    def __str__(self) -> str:
        return self.name


class Struct(DataType):
    """
    A C ``struct`` type definition or reference.

    Args:
        name: Optional struct tag name (``None`` for an anonymous ``struct``).
        members: Optional single :class:`StructMember` / :class:`FunctionPointer` or list of members.
        attributes: Optional :class:`Attribute` or sequence of attributes applied to the struct
            (e.g. ``struct __attribute__((packed)) foo { ... }``).
    """
    def __init__(
        self,
        name: str | None = None,
        members: (
            StructMember | FunctionPointer | StaticAssert
            | PySequence[StructMember | FunctionPointer | StaticAssert] | None
        ) = None,
        *,
        attributes: AttributeInput = None,
    ) -> None:
        super().__init__(name)
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.members: list[StructMember | FunctionPointer | StaticAssert] = []
        if members is not None:
            if isinstance(members, (StructMember, FunctionPointer, StaticAssert)):
                self.append(members)
            elif isinstance(members, PySequence) and not isinstance(members, str):
                for member in members:
                    self.append(member)
            else:
                raise TypeError('Invalid argument type for "elements"')

    def append(self, member: StructMember | FunctionPointer | StaticAssert) -> None:
        """
        Appends a new member field (or :class:`StaticAssert`) to the struct definition.

        Args:
            member: The :class:`StructMember`, named :class:`FunctionPointer`, or
                :class:`StaticAssert` to append.
        """
        if not isinstance(member, (StructMember, FunctionPointer, StaticAssert)):
            raise TypeError(
                f'Invalid type, expected "StructMember", "FunctionPointer", or "StaticAssert", got {str(type(member))}'
            )
        if isinstance(member, FunctionPointer) and not member.name:
            raise ValueError("FunctionPointer added directly to Struct must have a name")
        self.members.append(member)

    def make_member(self,
                    name: str,
                    data_type: str | DataType | Declaration,
                    *,
                    const: bool = False,
                    pointer: bool | int = False,
                    array: ArraySpec = None,
                    volatile: bool = False,
                    bit_width: int | None = None,
                    comment: CommentInput = None,
                    restrict: bool = False,
                    atomic: bool = False,
                    attributes: AttributeInput = None) -> StructMember:
        """
        Creates a new :class:`StructMember` and appends it to this struct.

        Args:
            name: Field identifier name.
            data_type: Field data type name, :class:`DataType`, or inline struct/union
                :class:`Declaration`.
            const: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
            pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer.
            array: Optional array dimension specification.
            volatile: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
            bit_width: Optional bit-field width (emits ``name : <bit_width>``).
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`Attribute` or sequence of attributes applied to the member.

        Returns:
            The newly created :class:`StructMember`.
        """
        member = StructMember(
            name,
            data_type,
            const=const,
            pointer=pointer,
            array=array,
            volatile=volatile,
            bit_width=bit_width,
            comment=comment,
            restrict=restrict,
            atomic=atomic,
            attributes=attributes,
        )
        self.members.append(member)
        return member


class UnionMember(StructMember):
    """
    A member field of a C ``union``.

    Args:
        name: Field identifier name.
        data_type: Field data type name, :class:`DataType`, or inline struct/union
            :class:`Declaration`.
        const: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
        pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer.
        array: Optional array dimension specification.
        volatile: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
        bit_width: Optional bit-field width (emits ``name : <bit_width>``).
        comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
    """


class Union(DataType):
    """
    A C ``union`` type definition or reference.

    Args:
        name: Optional union tag name (``None`` for an anonymous ``union``).
        members: Optional single :class:`UnionMember` / :class:`StructMember` / :class:`FunctionPointer`
            or list of members.
        attributes: Optional :class:`Attribute` or sequence of attributes applied to the union.
    """
    def __init__(
        self,
        name: str | None = None,
        members: (
            StructMember | FunctionPointer | StaticAssert
            | PySequence[StructMember | FunctionPointer | StaticAssert] | None
        ) = None,
        *,
        attributes: AttributeInput = None,
    ) -> None:
        super().__init__(name)
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.members: list[StructMember | FunctionPointer | StaticAssert] = []
        if members is not None:
            if isinstance(members, (StructMember, FunctionPointer, StaticAssert)):
                self.append(members)
            elif isinstance(members, PySequence) and not isinstance(members, str):
                for member in members:
                    self.append(member)
            else:
                raise TypeError('Invalid argument type for "members"')

    def append(self, member: StructMember | FunctionPointer | StaticAssert) -> None:
        """
        Appends a new member field (or :class:`StaticAssert`) to the union definition.

        Args:
            member: The :class:`UnionMember`, :class:`StructMember`, named
                :class:`FunctionPointer`, or :class:`StaticAssert` to append.
        """
        if not isinstance(member, (StructMember, FunctionPointer, StaticAssert)):
            raise TypeError(
                'Invalid type, expected "StructMember", "UnionMember", "FunctionPointer", '
                f'or "StaticAssert", got {str(type(member))}'
            )
        if isinstance(member, FunctionPointer) and not member.name:
            raise ValueError("FunctionPointer added directly to Union must have a name")
        self.members.append(member)

    def make_member(self,
                    name: str,
                    data_type: str | DataType | Declaration,
                    *,
                    const: bool = False,
                    pointer: bool | int = False,
                    array: ArraySpec = None,
                    volatile: bool = False,
                    bit_width: int | None = None,
                    comment: CommentInput = None,
                    restrict: bool = False,
                    atomic: bool = False,
                    attributes: AttributeInput = None) -> UnionMember:
        """
        Creates a new :class:`UnionMember` and appends it to this union.

        Args:
            name: Field identifier name.
            data_type: Field data type name, :class:`DataType`, or inline struct/union
                :class:`Declaration`.
            const: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
            pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer.
            array: Optional array dimension specification.
            volatile: When ``True``, qualifies the pointer if ``pointer`` is set, or the value type otherwise.
            bit_width: Optional bit-field width (emits ``name : <bit_width>``).
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`Attribute` or sequence of attributes applied to the member.

        Returns:
            The newly created :class:`UnionMember`.
        """
        member = UnionMember(
            name,
            data_type,
            const=const,
            pointer=pointer,
            array=array,
            volatile=volatile,
            bit_width=bit_width,
            comment=comment,
            restrict=restrict,
            atomic=atomic,
            attributes=attributes,
        )
        self.members.append(member)
        return member


class EnumMember(Element):
    """
    A member constant of a C ``enum``.

    Args:
        name: Enumerator identifier name (without the parent enum's ``prefix``).
        value: Optional explicit integer, string expression, or :class:`Element` value.
        prefix: Optional prefix prepended to ``name`` when rendered (automatically
            inherited when added to an :class:`Enum`).
        comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
    """
    def __init__(self,
                 name: str,
                 value: int | str | Element | None = None,
                 prefix: str = "",
                 comment: CommentInput = None) -> None:
        self.name = name
        self.prefix = prefix
        self.parent: Enum | None = None
        self.comment: Comment | None = _normalize_comment(comment)
        self.value: str | Element | None
        if value is None:
            self.value = None
        elif isinstance(value, bool):
            raise TypeError('value: Invalid type "bool" for EnumMember')
        elif isinstance(value, int):
            self.value = str(value)
        elif isinstance(value, (str, Element)):
            self.value = value
        else:
            raise TypeError(f'value: Invalid type, expected "int" | "str" | "Element", got {str(type(value))}')

    @property
    def full_name(self) -> str:
        """
        Returns the effective enumerator identifier including any prefix.
        """
        active_prefix = self.parent.prefix if self.parent is not None else self.prefix
        return f"{active_prefix}{self.name}"

    def __str__(self) -> str:
        return self.full_name


EnumMemberInput = EnumMember | str | tuple[str, int | str | Element | None]


class Enum(DataType):
    """
    A C ``enum`` type definition or reference.

    Args:
        name: Optional enum tag name (``None`` for an anonymous ``enum``).
        members: Optional initial enumerator(s). Accepts a single :class:`EnumMember`,
            ``str``, or ``(name, value)`` tuple; a list of any of those; or a ``dict``
            mapping enumerator names to values.
        prefix: Optional prefix string automatically prepended to every member's name
            when declared or referenced.
        attributes: Optional :class:`Attribute` or sequence of attributes applied to the enum.
    """
    def __init__(self,
                 name: str | None = None,
                 members: (
                     EnumMemberInput
                     | PySequence[EnumMemberInput]
                     | Mapping[str, int | str | Element | None]
                     | None
                 ) = None,
                 *,
                 prefix: str = "",
                 attributes: AttributeInput = None) -> None:
        super().__init__(name)
        self.prefix = prefix
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.members: list[EnumMember] = []
        if members is not None:
            if isinstance(members, Mapping):
                for key, val in members.items():
                    self.make_member(key, val)
            elif isinstance(members, (EnumMember, str)):
                self.append(members)
            elif isinstance(members, tuple):
                if (
                    len(members) == 2
                    and isinstance(members[0], str)
                    and not isinstance(members[1], (EnumMember, tuple))
                ):
                    self.make_member(members[0], members[1])
                else:
                    for item in members:
                        if isinstance(item, (EnumMember, str, tuple)):
                            self.append(item)
                        else:
                            raise TypeError(f'Invalid type for enum member: {str(type(item))}')
            elif isinstance(members, PySequence):
                for item in members:
                    if isinstance(item, (EnumMember, str, tuple)):
                        self.append(item)
                    else:
                        raise TypeError(f'Invalid type for enum member: {str(type(item))}')
            else:
                raise TypeError('Invalid argument type for "members"')

    def append(self, member: EnumMemberInput) -> "Enum":
        """
        Appends an enumerator to the enum definition.

        Args:
            member: An :class:`EnumMember`, a ``str`` name, or a ``(name, value)`` 2-tuple.

        Returns:
            This :class:`Enum` instance for method chaining.
        """
        if isinstance(member, EnumMember):
            member.parent = self
            self.members.append(member)
        elif isinstance(member, str):
            self.make_member(member)
        elif isinstance(member, tuple) and len(member) == 2:
            name, value = member
            if not isinstance(name, str):
                raise TypeError(f'Expected "str" for tuple member name, got {str(type(name))}')
            self.make_member(name, value)
        else:
            raise TypeError(f'Invalid type for enum member: {str(type(member))}')
        return self

    def make_member(self,
                    name: str,
                    value: int | str | Element | None = None,
                    comment: CommentInput = None) -> EnumMember:
        """
        Creates a new :class:`EnumMember`, appends it to this enum, and returns it.

        Args:
            name: Enumerator identifier name (without ``prefix``).
            value: Optional explicit integer, string expression, or :class:`Element` value.
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).

        Returns:
            The newly created :class:`EnumMember`.
        """
        member = EnumMember(name, value, prefix=self.prefix, comment=comment)
        member.parent = self
        self.members.append(member)
        return member


class TypeDef(DataType):
    """
    Type definition (typedef)
    """
    def __init__(self,
                 name: str,
                 base_type: str | DataType | Declaration,
                 *,
                 const: bool = False,
                 pointer: bool | int = False,
                 volatile: bool = False,
                 array: ArraySpec = None,
                 restrict: bool = False,
                 atomic: bool = False,
                 attributes: AttributeInput = None) -> None:
        super().__init__(name)
        self.const = const
        self.volatile = volatile
        self.atomic = atomic
        self.pointer: int = _normalize_pointer(pointer)
        self.array: ArraySpec = _validate_array_spec(array)
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.base_type: DataType | Declaration
        if isinstance(base_type, DataType):
            self.base_type = _wrap_anonymous_data_type(base_type)
        elif isinstance(base_type, str):
            self.base_type = Type(base_type)
        elif isinstance(base_type, Declaration):
            if not isinstance(base_type.element, DataType):
                err_msg = f'base_type: Declaration must declare a type, not {str(type(base_type.element))}'
                raise TypeError(err_msg)
            self.base_type = base_type
        else:
            err_msg = 'base_type: Invalid type, expected "str" | "DataType" | "Declaration",'
            err_msg += f' got {str(type(base_type))}'
            raise TypeError(err_msg)
        self.restrict: bool = _validate_restrict(restrict, self.pointer, self.base_type)

    def qualifier(self, name: str) -> bool:
        """
        Returns the status of named qualifier
        """
        if name == "const":
            return self.const
        if name == "volatile":
            return self.volatile
        if name in ("_Atomic", "atomic"):
            return self.atomic
        if name == "restrict":
            return self.restrict
        else:
            raise KeyError(name)

    def __str__(self) -> str:
        return self.name or ""


class Variable(Element):
    """
    Variable declaration
    """
    def __init__(self,
                 name: str,
                 data_type: str | DataType | Declaration,
                 *,
                 const: bool = False,
                 pointer: bool | int = False,
                 extern: bool = False,
                 static: bool = False,
                 array: ArraySpec = None,
                 volatile: bool = False,
                 restrict: bool = False,
                 atomic: bool = False,
                 register: bool = False,
                 thread_local: bool = False,
                 attributes: AttributeInput = None) -> None:
        if static and extern:
            raise ValueError("static and extern cannot be combined on the same Variable")
        if register and (static or extern or thread_local):
            raise ValueError("register cannot be combined with static, extern, or thread_local")
        self.name = name
        self.const = const
        self.volatile = volatile
        self.atomic = atomic
        self.pointer: int = _normalize_pointer(pointer)
        self.extern = extern
        self.static = static
        self.register = register
        self.thread_local = thread_local
        self.array: ArraySpec = _validate_array_spec(array)
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        self.data_type: DataType | Declaration
        if isinstance(data_type, DataType):
            self.data_type = _wrap_anonymous_data_type(data_type)
        elif isinstance(data_type, str):
            self.data_type = Type(data_type)
        elif isinstance(data_type, Declaration):
            if not isinstance(data_type.element, DataType):
                raise TypeError(f"data_type: Declaration must declare a DataType, not {str(type(data_type.element))}")
            self.data_type = data_type
        else:
            raise TypeError(str(type(data_type)))
        self.restrict: bool = _validate_restrict(restrict, self.pointer, self.data_type)

    def qualifier(self, name: str) -> bool:
        """
        Returns the status of named qualifier
        """
        qualifiers = {
            "const": self.const,
            "volatile": self.volatile,
            "_Atomic": self.atomic,
            "atomic": self.atomic,
            "restrict": self.restrict,
            "static": self.static,
            "extern": self.extern,
            "register": self.register,
            "_Thread_local": self.thread_local,
            "thread_local": self.thread_local,
        }
        return qualifiers[name]

    def __str__(self) -> str:
        return self.name


class Function(Element):
    """
    Function declaration
    """
    def __init__(
        self,
        name: str,
        return_type: str | DataType | None = None,
        *,
        static: bool = False,
        const: bool = False,  # const function (as seen in C++)
        extern: bool = False,
        params: Variable | FunctionPointer | PySequence[Variable | FunctionPointer] | None = None,
        inline: bool = False,
        variadic: bool = False,
        attributes: AttributeInput = None,
    ) -> None:
        self.name = name
        self.static = static
        self.const = const
        self.extern = extern
        self.inline = inline
        self.variadic = variadic
        self.attributes: list[Attribute] = _normalize_attributes(attributes)
        if isinstance(return_type, DataType):
            self.return_type = return_type
        elif isinstance(return_type, str):
            self.return_type = Type(return_type)
        elif return_type is None:  # None is a synomym for void
            self.return_type = Type("void")
        else:
            raise TypeError(str(type(return_type)))
        self.params: list[Variable | FunctionPointer] = []
        if params is not None:
            if isinstance(params, (Variable, FunctionPointer)):
                self.append(params)
            elif isinstance(params, PySequence) and not isinstance(params, str):
                for param in params:
                    self.append(param)

    def append(self, param: Variable | FunctionPointer) -> "Function":
        """
        Adds new function parameter
        """
        if not isinstance(param, (Variable, FunctionPointer)):
            raise TypeError("Expected Variable or FunctionPointer object")
        self.params.append(param)
        return self

    def make_param(self,
                   name: str,
                   data_type: str | DataType,
                   *,
                   const: bool = False,
                   pointer: bool | int = False,
                   array: ArraySpec = None,
                   volatile: bool = False,
                   restrict: bool = False,
                   atomic: bool = False,
                   register: bool = False,
                   attributes: AttributeInput = None) -> "Function":
        """
        Creates new Variable from arguments and adds as parameter
        """
        param = Variable(
            name,
            data_type,
            const=const,
            pointer=pointer,
            array=array,
            volatile=volatile,
            restrict=restrict,
            atomic=atomic,
            register=register,
            attributes=attributes,
        )
        return self.append(param)

    def __str__(self) -> str:
        return self.name


class Declaration(Element):
    """
    A declaration element for variables, functions, or data types.

    Args:
        element: The :class:`Variable`, :class:`Function`, or :class:`DataType`
            (including :class:`Struct`, :class:`Union`, :class:`Enum`, or
            :class:`TypeDef`) to declare.
        content: Optional initializer value (when ``element`` is a :class:`Variable`)
            or function body :class:`Sequence` (when ``element`` is a :class:`Function`).
    """
    def __init__(self,
                 element: Variable | Function | DataType,
                 content: Any | None = None) -> None:
        if isinstance(element, (Variable, Function, DataType)):
            self.element = element
            self.init_value: Any | None = None
            self.body: Sequence | None = None
        else:
            raise TypeError(f"element: Invalid type '{str(type(element))}'")
        if content is not None:
            if isinstance(element, (Variable, FunctionPointer)):
                self.init_value = content
            elif isinstance(element, Function):
                if isinstance(content, Sequence):
                    self.body = content
                else:
                    raise TypeError(
                        f"Expected Sequence for Function declaration content, got {str(type(content))}"
                    )
            else:
                raise ValueError("content only allowed for Variable, FunctionPointer, or Function declarations")


def _are_data_types_compatible(first: DataType | Declaration, second: DataType | Declaration) -> bool:
    if isinstance(first, Type) and isinstance(second, Type):
        same_qualifiers = (
            first.const == second.const
            and first.volatile == second.volatile
            and first.atomic == second.atomic
            and first.restrict == second.restrict
            and first.pointer == second.pointer
            and first.array == second.array
        )
        if isinstance(first.base_type, str) and isinstance(second.base_type, str):
            return same_qualifiers and first.base_type == second.base_type
        if isinstance(first.base_type, DataType) and isinstance(second.base_type, DataType):
            return same_qualifiers and _are_data_types_compatible(first.base_type, second.base_type)
        return False
    if type(first) is type(second) and isinstance(first, (Struct, Union, Enum, TypeDef)):
        assert isinstance(second, (Struct, Union, Enum, TypeDef))
        return first is second or (first.name is not None and first.name == second.name)
    return first is second


class MultiDeclaration(Element):
    """
    A multi-variable declaration sharing a common base type (e.g. ``int i = 0, j = 0, *k = NULL``).

    Each item may be a :class:`Variable`, a ``(Variable, init_value)`` 2-tuple,
    or a :class:`Declaration` wrapping a :class:`Variable`.
    """
    def __init__(self, *items: Variable | Declaration | tuple[Variable, Any]) -> None:
        if len(items) == 0:
            raise ValueError("MultiDeclaration requires at least one variable")
        self.declarations: list[Declaration] = []
        for item in items:
            if isinstance(item, Variable):
                self.declarations.append(Declaration(item))
            elif isinstance(item, Declaration):
                if not isinstance(item.element, Variable):
                    raise TypeError("MultiDeclaration only supports Variable declarations")
                self.declarations.append(item)
            elif isinstance(item, tuple) and len(item) == 2 and isinstance(item[0], Variable):
                self.declarations.append(Declaration(item[0], item[1]))
            else:
                raise TypeError(
                    f"Expected Variable, (Variable, init_value), or Declaration, got {str(type(item))}"
                )

        first_var = self.declarations[0].element
        assert isinstance(first_var, Variable)
        if len(self.declarations) > 1 and isinstance(first_var.data_type, Type) and first_var.data_type.pointer:
            raise ValueError(
                "Pointer flag on MultiDeclaration variables must be set on Variable(pointer=True), not Type"
            )

        def _var_decl_spec(var: Variable) -> tuple[bool, bool, bool, bool, bool, bool, bool]:
            return (
                var.static,
                var.extern,
                var.register,
                var.thread_local,
                var.const and not var.pointer,
                var.volatile and not var.pointer,
                var.atomic and not var.pointer,
            )

        first_spec = _var_decl_spec(first_var)
        for decl in self.declarations[1:]:
            var = decl.element
            assert isinstance(var, Variable)
            if var.attributes:
                raise ValueError("Attributes on MultiDeclaration must be placed on the first variable")
            if (_var_decl_spec(var) != first_spec
                    or not _are_data_types_compatible(first_var.data_type, var.data_type)):
                raise ValueError(
                    "All variables in MultiDeclaration must share the same base data type and storage class"
                )


class FunctionCall(Element):
    """
    Function call expression
    """
    def __init__(self,
                 name: str | Function,
                 args: PySequence[int | float | str | Element] | None = None) -> None:
        if isinstance(name, Function):
            num_given = 0 if args is None else len(args)
            num_expected = len(name.params)
            if name.variadic:
                if num_given < num_expected:
                    raise ValueError(
                        f"Function '{name.name}' expects at least {num_expected} argument(s), got {num_given}"
                    )
            elif num_given != num_expected:
                raise ValueError(
                    f"Function '{name.name}' expects {num_expected} argument(s), got {num_given}"
                )
            self.name = name.name
        elif isinstance(name, str):
            self.name = name
        else:
            raise TypeError(f'name: Invalid type, expected "str" | "Function", got {str(type(name))}')
        self.args: list[str | Element] = []
        if args is not None:
            for arg in args:
                self.append(arg)

    def append(self, arg: int | float | str | Element) -> "FunctionCall":
        """
        Appends argument to function call, can be chained
        """
        if isinstance(arg, (int, float)):
            self.args.append(str(arg))
        elif isinstance(arg, (str, Element)):
            self.args.append(arg)
        else:
            raise NotImplementedError(str(type(arg)))
        return self


class FunctionReturn(Element):
    """
    Function return expression
    """
    def __init__(self,
                 expression: int | float | bool | str | Element | None = None) -> None:
        self.expression: str | Element | None
        if expression is None:
            self.expression = None
        elif isinstance(expression, bool):
            self.expression = "true" if expression else "false"
        elif isinstance(expression, (int, float)):
            self.expression = str(expression)
        elif isinstance(expression, (str, Element)):
            self.expression = expression
        else:
            raise NotImplementedError(str(type(expression)))


class Assignment(Element):
    """
    Assignment has a left-hand-side and right-hand-side expressions
    """
    def __init__(self, lhs: Any, rhs: Any) -> None:
        self.lhs = self._check_and_convert(lhs)
        self.rhs = self._check_and_convert(rhs)

    def _check_and_convert(self, elem: Any) -> str | Element:
        if isinstance(elem, bool):
            return "true" if elem else "false"
        elif isinstance(elem, (int, float, str)):
            return str(elem)
        elif isinstance(elem, Element):
            return elem
        else:
            raise NotImplementedError(str(type(elem)))


class Statement(Element):
    """
    A statement can contain one or more expressions
    """
    def __init__(self, expression: Any) -> None:
        self.parts: tuple[str | Element, ...]
        parts: list[str | Element] = []
        if isinstance(expression, (list, tuple)):
            for part in expression:
                if isinstance(part, Statement) and not isinstance(part, GotoStatement):
                    parts.extend(part.parts)
                else:
                    parts.append(self._check_and_convert(part))
        else:
            parts.append(self._check_and_convert(expression))
        if len(parts) == 0:
            raise ValueError("Statement requires at least one expression")
        self.parts = tuple(parts)

    def _check_and_convert(self, elem: Any) -> str | Element:
        if isinstance(elem, bool):
            return "true" if elem else "false"
        elif isinstance(elem, (int, float, str)):
            return str(elem)
        elif isinstance(elem, Element):
            return elem
        else:
            raise NotImplementedError(str(type(elem)))


_SIMPLE_C_ESCAPES: dict[str, str] = {
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}


def _escape_c_string(text: str) -> str:
    out: list[str] = []
    length = len(text)
    for idx, ch in enumerate(text):
        mapped = _SIMPLE_C_ESCAPES.get(ch)
        if mapped is not None:
            out.append(mapped)
        elif ch == "\0":
            next_is_octal = (idx + 1 < length) and ("0" <= text[idx + 1] <= "7")
            out.append("\\000" if next_is_octal else "\\0")
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append(f"\\{ord(ch):03o}")
        else:
            out.append(ch)
    return "".join(out)


class StringLiteral(Element):
    """
    Double-quoted C string literal (single-line or multi-line concatenated).

    Args:
        text: Raw or unescaped string content, or a sequence of string chunks for
            adjacent C string literals.
        escape: When ``True``, escapes special C characters (``\\``, ``"``, ``\\n``,
            ``\\r``, ``\\t``, ``\\0``, and control bytes). Defaults to ``False``.
        multiline: When ``True``, splits multi-line text (or sequence chunks) across
            indented lines as adjacent C string literals. Defaults to ``False``.
    """
    def __init__(
        self,
        text: str | PySequence[str],
        *,
        escape: bool = False,
        multiline: bool = False,
    ) -> None:
        self.escape = escape
        self.multiline = multiline
        raw_segments: list[str]
        if isinstance(text, str):
            self.text = text
            raw_segments = text.splitlines(keepends=True) if (multiline and text) else [text]
        elif isinstance(text, PySequence):
            for item in text:
                if not isinstance(item, str):
                    raise TypeError(f'StringLiteral sequence items must be "str", got {str(type(item))}')
            raw_segments = list(text) if len(text) > 0 else [""]
            self.text = "".join(raw_segments)
        else:
            raise TypeError(f'text: Expected "str" | Sequence[str], got {str(type(text))}')
        self.segments: list[str] = [_escape_c_string(seg) for seg in raw_segments] if escape else raw_segments


def _normalize_designator(designator: str | int | None) -> str | None:
    if designator is None:
        return None
    if isinstance(designator, bool):
        raise TypeError('designator: Invalid type "bool"')
    if isinstance(designator, int):
        return f"[{designator}]"
    if isinstance(designator, str):
        if not designator:
            raise ValueError("designator must not be empty")
        return designator if designator.startswith((".", "[")) else f".{designator}"
    raise TypeError(f'designator: Expected "str" | "int" | None, got {str(type(designator))}')


class InitializerEntry(Element):
    """
    Single entry inside an :class:`Initializer` with optional C99 designator and trailing comment.

    Args:
        value: Entry initializer value (scalar, string expression, :class:`Element`,
            ``list``, ``dict``, or nested :class:`Initializer`).
        designator: Optional struct field designator (``"field"`` or ``".field"``) or
            integer array index designator (``0`` -> ``"[0]"``).
        comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
    """
    def __init__(
        self,
        value: Any,
        *,
        designator: str | int | None = None,
        comment: CommentInput = None,
    ) -> None:
        self.value = value
        self.designator: str | None = _normalize_designator(designator)
        self.comment: Comment | None = _normalize_comment(comment)


class InitializerRow(Element):
    """
    Group of flat array initializer values emitted on a single line without nested braces,
    optionally followed by a trailing comment.

    Args:
        values: Non-empty sequence of flat initializer values for one row.
        comment: Optional trailing comment (``str`` for ``// ...`` or :class:`Comment`).
    """
    def __init__(
        self,
        values: PySequence[Any],
        *,
        comment: CommentInput = None,
    ) -> None:
        if isinstance(values, (str, bytes)) or not isinstance(values, PySequence):
            raise TypeError(f"values: Expected Sequence, got {str(type(values))}")
        if len(values) == 0:
            raise ValueError("InitializerRow requires at least one value")
        self.values: list[Any] = list(values)
        self.comment: Comment | None = _normalize_comment(comment)


class Initializer(Element):
    """
    Formatted C brace-enclosed array or struct initializer (``{ ... }``).

    Args:
        items: Optional sequence of values / :class:`InitializerEntry` / :class:`InitializerRow`
            objects, or a mapping of ``field_name -> value`` for designated struct initializers.
        multiline: When ``True`` (the default), formats non-empty entries across indented lines.
            When ``False``, renders inline on a single line (unless an entry has a
            :class:`LineComment`).
        items_per_line: Optional positive integer chunk size for wrapping flat array elements
            into rows of up to ``items_per_line`` values per line.
        trailing_comma: When ``True`` (the default), appends a trailing comma after the final
            entry in multi-line mode.
        space_around_equals: When ``True`` (the default), emits spaces around ``=`` in
            designated entries (``.field = value``).
    """
    def __init__(
        self,
        items: PySequence[Any] | Mapping[str | int, Any] | None = None,
        *,
        multiline: bool = True,
        items_per_line: int | None = None,
        trailing_comma: bool = True,
        space_around_equals: bool = True,
    ) -> None:
        if items_per_line is not None:
            if isinstance(items_per_line, bool) or not isinstance(items_per_line, int):
                raise TypeError(f'items_per_line: Expected "int" | None, got {str(type(items_per_line))}')
            if items_per_line < 1:
                raise ValueError(f"items_per_line must be >= 1, got {items_per_line}")
        self.multiline = multiline
        self.items_per_line = items_per_line
        self.trailing_comma = trailing_comma
        self.space_around_equals = space_around_equals
        self.items: list[Any] = []
        if items is not None:
            if isinstance(items, Mapping):
                for key, val in items.items():
                    if isinstance(val, InitializerEntry) and val.designator is None:
                        self.items.append(InitializerEntry(val.value, designator=key, comment=val.comment))
                    else:
                        self.items.append(InitializerEntry(val, designator=key))
            elif isinstance(items, PySequence) and not isinstance(items, (str, bytes)):
                self.items.extend(items)
            else:
                raise TypeError(f"items: Expected Sequence or Mapping, got {str(type(items))}")

    def __len__(self) -> int:
        return len(self.items)

    def append(
        self,
        value: Any,
        *,
        designator: str | int | None = None,
        comment: CommentInput = None,
    ) -> "Initializer":
        """
        Appends an item (or designated/commented :class:`InitializerEntry`) to this initializer.
        """
        if designator is not None or comment is not None:
            self.items.append(InitializerEntry(value, designator=designator, comment=comment))
        else:
            self.items.append(value)
        return self

    def add_row(
        self,
        values: PySequence[Any],
        *,
        comment: CommentInput = None,
    ) -> "Initializer":
        """
        Appends a flat multi-element :class:`InitializerRow` on a single line.
        """
        self.items.append(InitializerRow(values, comment=comment))
        return self


class Sequence:
    """
    A sequence of statements, comments or whitespace
    """
    def __init__(self, elements: Any | PySequence[Any] | None = None) -> None:
        self.elements: list[Any] = []
        if elements is not None:
            if isinstance(elements, PySequence) and not isinstance(elements, str):
                for elem in elements:
                    self.append(elem)
            else:
                self.append(elements)

    def __len__(self) -> int:
        return len(self.elements)

    def append(self, elem: Any) -> "Sequence":
        """
        Appends one element to this sequence
        """
        self.elements.append(elem)
        return self

    def extend(self, seq: "Sequence") -> "Sequence":
        """
        Extends this sequence with items from another sequence
        """
        if isinstance(seq, Sequence):
            self.elements.extend(seq.elements)
        else:
            raise TypeError("seq must be of type Sequence")
        return self


class IfStatement(Element):
    """
    If / else-if / else statement.

    Args:
        condition: Optional initial ``if`` condition expression (or :class:`Sequence`
            of condition parts).
        branch: Optional initial ``if`` branch (:class:`Statement` for an unbraced
            single-line branch, or :class:`Sequence` for a braced block).
    """
    def __init__(self,
                 condition: Any | None = None,
                 branch: Statement | Sequence | None = None) -> None:
        self.conditions: list[Any] = []
        self.branches: list[Statement | Sequence] = []
        if condition is not None or branch is not None:
            if condition is None or branch is None:
                raise ValueError("Both condition and branch must be provided when initializing IfStatement")
            self.append(condition, branch)

    def append(self,
               condition: Any | None,
               branch: Statement | Sequence) -> "IfStatement":
        """
        Appends a conditional branch, or a final ``else`` branch when ``condition`` is ``None``.

        Args:
            condition: Condition expression for an ``if`` or ``else if`` branch, or ``None``
                for the unconditional final ``else`` branch.
            branch: Branch body (:class:`Statement` or :class:`Sequence`).

        Returns:
            This :class:`IfStatement` instance for method chaining.
        """
        if len(self.conditions) != len(self.branches):
            raise RuntimeError("Cannot append branch after a final else branch (condition=None)")
        if condition is None:
            if len(self.branches) == 0:
                raise ValueError("First branch of IfStatement must have a condition")
        else:
            self.conditions.append(self._check_and_convert_condition(condition))

        if isinstance(branch, (Sequence, Statement)):
            self.branches.append(branch)
        else:
            raise TypeError(f"Expected Statement or Sequence for branch, got {str(type(branch))}")
        return self

    def else_if(self,
                condition: Any,
                branch: Statement | Sequence) -> "IfStatement":
        """
        Appends an ``else if`` branch.

        Args:
            condition: Condition expression for the ``else if`` branch.
            branch: Branch body (:class:`Statement` or :class:`Sequence`).

        Returns:
            This :class:`IfStatement` instance for method chaining.
        """
        if condition is None:
            raise ValueError("else_if requires a condition")
        if len(self.branches) == 0:
            raise RuntimeError("Cannot call else_if before the initial if branch")
        return self.append(condition, branch)

    def else_branch(self,
                    branch: Statement | Sequence) -> "IfStatement":
        """
        Appends the final unconditional ``else`` branch.

        Args:
            branch: Branch body (:class:`Statement` or :class:`Sequence`).

        Returns:
            This :class:`IfStatement` instance for method chaining.
        """
        return self.append(None, branch)

    def _check_and_convert_condition(self, cond: Any) -> Any:
        if isinstance(cond, bool):
            return "true" if cond else "false"
        if isinstance(cond, (int, float, str)):
            return str(cond)
        if isinstance(cond, (Element, Sequence)):
            return cond
        if isinstance(cond, (list, tuple)):
            return [self._check_and_convert_condition(part) for part in cond]
        raise NotImplementedError(str(type(cond)))


class NamedLabel(Element):
    """
    Named label for goto statements
    """
    def __init__(self, name: str) -> None:
        self.name = name

    def __str__(self) -> str:
        return self.name


class BreakStatement(Statement):
    """
    Break statement
    """
    def __init__(self) -> None:
        super().__init__("break")


class ContinueStatement(Statement):
    """
    Continue statement
    """
    def __init__(self) -> None:
        super().__init__("continue")


class GotoStatement(Statement):
    """
    Goto statement
    """
    def __init__(self, label: str | NamedLabel) -> None:
        if not isinstance(label, (str, NamedLabel)):
            raise TypeError(f'label: Invalid type, expected "str" | "NamedLabel", got {str(type(label))}')
        super().__init__("goto")
        self.label = label


class ReturnStatement(Statement):
    """
    Return statement
    """
    def __init__(self,
                 expression: int | float | bool | str | Element | None = None) -> None:
        super().__init__(FunctionReturn(expression))


class StaticAssert(Statement):
    """
    A C11 ``_Static_assert`` / C23 ``static_assert`` compile-time assertion statement.

    Emits ``_Static_assert(<condition>, "<message>");`` when
    :attr:`~cfile.style.StyleOptions.standard` is earlier than :attr:`~cfile.style.CStd.C23`
    (defaulting ``message`` to ``""`` if omitted for C11/C17 compliance), and
    ``static_assert(<condition>, "<message>");`` or ``static_assert(<condition>);``
    in :attr:`~cfile.style.CStd.C23` and later.

    Args:
        condition: Compile-time constant expression (``str`` or :class:`Element`).
        message: Optional diagnostic message string (auto-quoted and C-escaped) or
            :class:`StringLiteral`.
    """
    def __init__(self,
                 condition: str | Element,
                 message: str | StringLiteral | None = None) -> None:
        if not isinstance(condition, (str, Element)):
            raise TypeError(f'condition: Expected "str" | "Element", got {str(type(condition))}')
        if isinstance(condition, str) and not condition:
            raise ValueError("StaticAssert condition must be non-empty")
        self.message: StringLiteral | None
        if message is None:
            self.message = None
        elif isinstance(message, StringLiteral):
            self.message = message
        elif isinstance(message, str):
            self.message = StringLiteral(message, escape=True)
        else:
            raise TypeError(f'message: Expected "str" | "StringLiteral" | None, got {str(type(message))}')
        self.condition: str | Element = condition
        super().__init__(condition)


class SwitchLabel(Element):
    """
    Case label inside a switch statement
    """
    def __init__(self, value: int | str | Element) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, str, Element)):
            raise TypeError(f'value: Invalid type, expected "int" | "str" | "Element", got {str(type(value))}')
        self.value: str | Element = str(value) if isinstance(value, int) else value


class SwitchDefault(Element):
    """
    Default label inside a switch statement
    """


class SwitchStatement(Element):
    """
    Switch statement
    """
    def __init__(self,
                 expression: Any,
                 body: Statement | Sequence | None = None) -> None:
        self.expression = self._check_and_convert_expression(expression)
        self.body: Statement | Sequence = _convert_control_body(body)

    def _check_and_convert_expression(self, expr: Any) -> str | Element:
        if isinstance(expr, bool):
            return "true" if expr else "false"
        if isinstance(expr, (int, float, str)):
            return str(expr)
        if isinstance(expr, Element):
            return expr
        raise NotImplementedError(str(type(expr)))


def _convert_control_body(body: Statement | Sequence | None) -> Statement | Sequence:
    if body is None:
        return Sequence()
    if isinstance(body, (Sequence, Statement)):
        return body
    raise TypeError(f"Expected Statement or Sequence for body, got {str(type(body))}")


def _check_and_convert_condition(cond: Any) -> Any:
    if isinstance(cond, bool):
        return "true" if cond else "false"
    if isinstance(cond, (int, float, str)):
        return str(cond)
    if isinstance(cond, (Element, Sequence)):
        return cond
    if isinstance(cond, (list, tuple)):
        return [_check_and_convert_condition(part) for part in cond]
    raise NotImplementedError(str(type(cond)))


class WhileStatement(Element):
    """
    C ``while`` loop statement.

    Args:
        condition: Loop continuation condition expression (or :class:`Sequence`
            of condition parts).
        body: Loop body (:class:`Statement` for an unbraced single-line body,
            :class:`Sequence` for a braced block, or ``None`` for an empty block).
    """
    def __init__(self,
                 condition: Any,
                 body: Statement | Sequence | None = None) -> None:
        if condition is None:
            raise ValueError("WhileStatement requires a condition")
        self.condition = _check_and_convert_condition(condition)
        self.body: Statement | Sequence = _convert_control_body(body)


class DoWhileStatement(Element):
    """
    C ``do ... while`` loop statement.

    Args:
        body: Loop body (:class:`Statement` for an unbraced single-line body,
            :class:`Sequence` for a braced block, or ``None`` for an empty block).
        condition: Loop continuation condition expression (or :class:`Sequence`
            of condition parts).
    """
    def __init__(self,
                 body: Statement | Sequence | None,
                 condition: Any) -> None:
        if condition is None:
            raise ValueError("DoWhileStatement requires a condition")
        self.body: Statement | Sequence = _convert_control_body(body)
        self.condition = _check_and_convert_condition(condition)


class ForStatement(Element):
    """
    C ``for`` loop statement.

    Args:
        init: Optional initialization clause (:class:`Declaration`, :class:`MultiDeclaration`,
            :class:`Assignment`, :class:`Statement`, :class:`Element`, or ``str``).
        condition: Optional loop continuation condition expression.
        update: Optional iteration update expression (:class:`Assignment`,
            :class:`Statement`, :class:`Element`, or ``str``).
        body: Loop body (:class:`Statement` for an unbraced single-line body,
            :class:`Sequence` for a braced block, or ``None`` for an empty block).
    """
    def __init__(self,
                 init: Any | None = None,
                 condition: Any | None = None,
                 update: Any | None = None,
                 body: Statement | Sequence | None = None) -> None:
        self.init = self._check_and_convert_clause(init)
        self.condition = _check_and_convert_condition(condition) if condition is not None else None
        self.update = self._check_and_convert_clause(update)
        self.body: Statement | Sequence = _convert_control_body(body)

    def _check_and_convert_clause(self, clause: Any | None) -> Any | None:
        if clause is None:
            return None
        if isinstance(clause, Statement):
            if len(clause.parts) == 1:
                return self._check_and_convert_clause(clause.parts[0])
            return [self._check_and_convert_clause(part) for part in clause.parts]
        return _check_and_convert_condition(clause)
