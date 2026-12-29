"""
cfile writer
"""
# pylint: disable=consider-using-with
from collections.abc import Sequence as PySequence
from dataclasses import dataclass
from io import StringIO
from typing import TextIO, Any, Callable
from cfile import core
import cfile.style as c_style


@dataclass
class _InitLine:
    """Normalized line representation for formatted initializers."""

    entries: list[tuple[str | None, Any]]
    comment: core.Comment | None = None


@dataclass(frozen=True)
class _Qualifiers:
    """Internal bundle of C type qualifiers for declarator formatting."""

    const: bool = False
    volatile: bool = False
    atomic: bool = False
    restrict: bool = False

    def any(self) -> bool:
        """Returns True if any qualifier is set."""
        return self.const or self.volatile or self.atomic or self.restrict


class Formatter:
    """
    Low-level text buffer and indentation manager used by :class:`Writer`.

    Args:
        indent_width: Number of indentation characters per indentation level.
        indentation_char: Character used for indentation (typically ``" "`` or ``"\\t"``).
    """
    def __init__(self, indent_width: int,
                 indentation_char: str) -> None:
        self.file_path: str | None = None
        self.fh: TextIO = StringIO()  # pylint: disable=invalid-name
        self.indentation_char: str = indentation_char
        self.white_space_char: str = " "
        self.indent_width = indent_width  # Number of characters (spaces) per indendation
        self.indentation_level: int = 0  # current indentation level
        self.indentation_str: str = ""
        self.line_number: int = 0
        self.column: int = 0
        self.has_content_on_line: bool = False

    def _str_open(self) -> None:
        self.fh = StringIO()
        self.line_number = 1
        self.column = 0
        self.has_content_on_line = False
        self.indentation_level = 0
        self.indentation_str = ""

    def _open(self, file_path: str) -> None:
        self.fh = open(file_path, "w", encoding="utf-8")
        self.file_path = file_path
        self.line_number = 1
        self.column = 0
        self.has_content_on_line = False
        self.indentation_level = 0
        self.indentation_str = ""

    def _close(self) -> None:
        self.fh.close()

    def _indent(self) -> None:
        self.indentation_level += 1
        self.indentation_str = self.indentation_char * \
            (self.indentation_level * self.indent_width)

    def _dedent(self) -> None:
        self.indentation_level -= 1
        if self.indentation_level == 0:
            self.indentation_str = ""
        else:
            self.indentation_str = self.indentation_char * \
                (self.indentation_level * self.indent_width)

    def _start_line(self) -> None:
        self.fh.write(self.indentation_str)
        self.column += len(self.indentation_str)

    def _write(self, text: str) -> None:
        self.fh.write(text)
        self.column += len(text)
        if text:
            self.has_content_on_line = True

    def _write_line(self, text: str) -> None:
        self._write(text)
        self._eol()

    def _eol(self) -> None:
        self.fh.write("\n")
        self.line_number += 1
        self.column = 0
        self.has_content_on_line = False


class Writer(Formatter):
    """
    High-level C code generator that renders a :class:`~cfile.core.Sequence` or
    single :class:`~cfile.core.Element` into formatted C source code.

    Args:
        style: Formatting options controlling brace placement, indentation, pointer
            alignment, and label indentation. When ``None``, a default
            :class:`~cfile.style.StyleOptions` instance is used.
    """
    def __init__(self, style: c_style.StyleOptions | None = None) -> None:
        if style is None:
            style = c_style.StyleOptions()
        super().__init__(style.indent_width, style.indent_char)
        self.style = style
        self.switcher_all: dict[str, Callable[[Any], None]] = {
            "Type": self._write_base_type,
            "TypeDef": self._write_typedef_usage,
            "Struct": self._write_struct_usage,
            "Union": self._write_union_usage,
            "Enum": self._write_enum_usage,
            "EnumMember": self._write_enum_member_usage,
            "Variable": self._write_variable_usage,
            "Function": self._write_function_usage,
            "FunctionPointer": self._write_function_pointer_usage,
            "Declaration": self._write_declaration,
            "MultiDeclaration": self._write_multi_declaration,
            "Attribute": self._write_attribute,
            "Assignment": self._write_assignment,
            "StringLiteral": self._write_string_literal,
            "Initializer": self._write_formatted_initializer,
            "FunctionReturn": self._write_func_return,
            "FunctionCall": self._write_func_call,
            "Blank": self._write_blank,
            "Whitespace": self._write_whitespace,
            "LineComment": self._write_line_comment,
            "BlockComment": self._write_block_comment,
            "Sequence": self._write_block,
            "Statement": self._write_statement,
            "BreakStatement": self._write_statement,
            "ContinueStatement": self._write_statement,
            "GotoStatement": self._write_statement,
            "ReturnStatement": self._write_statement,
            "StaticAssert": self._write_statement,
            "IfStatement": self._write_if_statement,
            "NamedLabel": self._write_named_label,
            "SwitchLabel": self._write_switch_label,
            "SwitchDefault": self._write_switch_default,
            "SwitchStatement": self._write_switch_statement,
            "WhileStatement": self._write_while_statement,
            "DoWhileStatement": self._write_do_while_statement,
            "ForStatement": self._write_for_statement,
            "Line": self._write_line_element,
            "Directive": self._write_directive,
            "IncludeDirective": self._write_directive,
            "IncludeNextDirective": self._write_directive,
            "EmbedDirective": self._write_directive,
            "DefineDirective": self._write_directive,
            "UndefDirective": self._write_directive,
            "IfDirective": self._write_directive,
            "IfdefDirective": self._write_directive,
            "IfndefDirective": self._write_directive,
            "ElifDirective": self._write_directive,
            "ElifdefDirective": self._write_directive,
            "ElifndefDirective": self._write_directive,
            "ElseDirective": self._write_directive,
            "EndifDirective": self._write_directive,
            "LineDirective": self._write_directive,
            "ErrorDirective": self._write_directive,
            "WarningDirective": self._write_directive,
            "PragmaDirective": self._write_directive,
            "Extern": self._write_extern,
            "ExternCGuard": self._write_extern_c_guard,
        }
        self._pp_stack: list[int] = []
        self._next_ifndef_is_guard: bool = False

    def write_file(self, sequence: core.Sequence, file_path: str) -> None:
        """
        Writes a sequence of C code elements to a file on disk using the configured format style.

        The generated file always ends with a trailing newline.

        Args:
            sequence: The code sequence to render.
            file_path: Destination file path to write (UTF-8 encoded).
        """
        self._open(file_path)
        self._write_sequence(sequence)
        self._close()

    def write_str(self, elem: core.Sequence | core.Element, trim_end: bool = True) -> str:
        """
        Writes a :class:`~cfile.core.Sequence` or single :class:`~cfile.core.Element`
        to a string using the configured format style.

        Args:
            elem: The code sequence or single element to render.
            trim_end: When ``True`` (the default), removes the trailing newline ``"\\n"``
                at the end of the rendered output so the returned string can be passed
                directly to ``print()`` without producing an extra blank line. Set to
                ``False`` to preserve the trailing newline.

        Returns:
            The rendered C source code as a string.
        """
        if not isinstance(elem, (core.Sequence, core.Element)):
            raise TypeError(f"Expected Sequence or Element, got {str(type(elem))}")
        self._str_open()
        self._pp_stack = []
        self._next_ifndef_is_guard = False
        if isinstance(elem, core.Sequence):
            self._write_sequence(elem)
        else:
            self._write_element(elem)
        assert isinstance(self.fh, StringIO)
        value = self.fh.getvalue()
        return value.removesuffix("\n") if trim_end else value

    def write_str_elem(self, elem: Any, trim_end: bool = True) -> str:
        """
        Writes a single C code element to a string using the configured format style.

        Args:
            elem: A single :class:`~cfile.core.Element` or :class:`~cfile.core.Block`
                to render.
            trim_end: When ``True`` (the default), removes any trailing newline ``"\\n"``
                from the end of the rendered element string. Set to ``False`` to preserve
                the trailing newline.

        Returns:
            The rendered C element as a string.
        """
        self._str_open()
        self._pp_stack = []
        self._next_ifndef_is_guard = False
        self._write_element(elem)
        assert isinstance(self.fh, StringIO)
        value = self.fh.getvalue()
        return value.removesuffix("\n") if trim_end else value

    def _write_element(self, elem: Any) -> None:
        class_name = elem.__class__.__name__
        write_method = self.switcher_all.get(class_name, None)
        if write_method is not None:
            write_method(elem)
        else:
            raise NotImplementedError(f"Found no writer for element {class_name}")

    def _write_sequence(self, sequence: core.Sequence) -> None:
        """
        Writes a sequence
        """
        num_elements = len(sequence.elements)
        for i, elem in enumerate(sequence.elements):
            if isinstance(elem, list):
                tmp = core.Line(elem)
                self._start_line_for_element(tmp)
                self._write_line_element(tmp)
            elif isinstance(elem, core.Function):
                self._start_line()
                self._write_function_usage(elem)
            elif isinstance(elem, core.Statement):
                self._start_line()
                self._write_statement(elem)
                self._eol()
            elif isinstance(elem, core.LineComment):
                self._start_line_for_element(elem)
                self._write_line_comment(elem)
                self._eol()
            elif isinstance(elem, core.BlockComment):
                self._start_line_for_element(elem)
                self._write_block_comment(elem)
                if elem.width == 0:
                    self._eol()
            elif isinstance(elem, (core.SwitchLabel, core.SwitchDefault)):
                next_is_block = (i + 1 < num_elements) and isinstance(sequence.elements[i + 1], core.Sequence)
                self._write_case_element_in_sequence(elem, next_is_block)
            elif isinstance(elem, core.NamedLabel):
                self._write_named_label_in_sequence(elem)
            elif isinstance(elem, core.Sequence):
                prev_elem = sequence.elements[i - 1] if i > 0 else None
                self._write_block_in_sequence(elem, prev_elem)
            elif isinstance(elem, core.Line):
                self._start_line_for_element(elem)
                self._write_line_element(elem)
            elif isinstance(elem, core.Directive):
                if self._is_include_guard(sequence, i):
                    self._next_ifndef_is_guard = True
                self._start_line()
                self._write_directive(elem)
                self._eol()
            else:
                self._start_line()
                class_name = elem.__class__.__name__
                write_method = self.switcher_all.get(class_name, None)
                if write_method is not None:
                    write_method(elem)
                else:
                    raise NotImplementedError(f"Found no writer for element {class_name}")

    def _start_line_for_element(self, elem: core.Element) -> None:
        if isinstance(elem, core.Comment) and elem.absolute:
            return
        if isinstance(elem, core.Line) and len(elem.parts) > 0:
            first_part = elem.parts[0]
            if isinstance(first_part, core.Comment) and first_part.absolute:
                return
        self._start_line()

    def _is_include_guard(self, sequence: core.Sequence, index: int) -> bool:
        if len(self._pp_stack) != 0 or index + 1 >= len(sequence.elements):
            return False
        elem = sequence.elements[index]
        next_elem = sequence.elements[index + 1]
        return (
            isinstance(elem, core.IfndefDirective)
            and isinstance(next_elem, core.DefineDirective)
            and next_elem.left == elem.identifier
            and next_elem.params is None
            and next_elem.right is None
            and next_elem.right_elem is None
        )

    def _write_case_element_in_sequence(self,
                                        elem: core.SwitchLabel | core.SwitchDefault,
                                        next_is_block: bool) -> None:
        outdented = self.indentation_level > 0
        if outdented:
            self._dedent()
        self._start_line()
        if isinstance(elem, core.SwitchLabel):
            self._write_switch_label(elem)
        else:
            self._write_switch_default(elem)
        if outdented:
            self._indent()
        attach_case_block = (
            next_is_block
            and not self.style.brace_wrapping.after_case_label
            and not self.style.indent_case_blocks
        )
        if not attach_case_block:
            self._eol()

    def _write_named_label_in_sequence(self, elem: core.NamedLabel) -> None:
        if not self.style.indent_goto_labels:
            label_indent = ""
        else:
            label_level = max(0, self.indentation_level - 1)
            label_indent = self.indentation_char * (label_level * self.indent_width)
        self._write(label_indent)
        self._write_named_label(elem)
        self._eol()

    def _write_block_in_sequence(self, elem: core.Sequence, prev_elem: Any) -> None:
        prev_is_func_decl = (
            isinstance(prev_elem, core.Declaration)
            and isinstance(prev_elem.element, core.Function)
            and prev_elem.body is None
        )
        prev_is_case_label = isinstance(prev_elem, (core.SwitchLabel, core.SwitchDefault))

        if prev_is_func_decl:
            if self.style.brace_wrapping.after_function:
                self._eol()
                self._start_line()
                self._write_block(elem)
            else:
                self._write(" ")
                self._write_block(elem)
        elif prev_is_case_label:
            if not self.style.brace_wrapping.after_case_label and not self.style.indent_case_blocks:
                outdented = self.indentation_level > 0
                if outdented:
                    self._dedent()
                self._write(" ")
                self._write_block(elem)
                if outdented:
                    self._indent()
            elif not self.style.indent_case_blocks:
                outdented = self.indentation_level > 0
                if outdented:
                    self._dedent()
                self._start_line()
                self._write_block(elem)
                if outdented:
                    self._indent()
            else:
                self._start_line()
                self._write_block(elem)
        else:
            self._start_line()
            self._write_block(elem)

    def _write_line_element(self, elem: core.Line) -> None:
        for i, part in enumerate(elem.parts):
            if i > 0 and not isinstance(part, core.Comment):
                self._write(" ")
            self._write_line_part(part)
        self._eol()

    def _write_line_part(self, elem: str | core.Element) -> None:
        if isinstance(elem, core.Element):
            class_name = elem.__class__.__name__
            write_method = self.switcher_all.get(class_name, None)
            if write_method is not None:
                write_method(elem)
            else:
                raise NotImplementedError(f"Found no writer for element {class_name}")
        elif isinstance(elem, str):
            self._write(elem)
        else:
            raise NotImplementedError(str(type(elem)))

    def _write_blank(self, white_space: core.Blank) -> None:  # pylint: disable=unused-argument
        """
        Writes blank line
        """
        self._write_line("")

    def _write_whitespace(self, white_space: core.Whitespace) -> None:
        """
        Writes whitespace
        """
        self._write(self.white_space_char * white_space.width)

    def _write_comment_padding(self, elem: core.Comment) -> None:
        if elem.absolute:
            if self.has_content_on_line:
                if self.column < elem.padding:
                    self._write(" " * (elem.padding - self.column))
                else:
                    self._write(" ")
            elif self.column < elem.padding:
                self._write(" " * (elem.padding - self.column))
        elif self.has_content_on_line:
            self._write(" " * elem.padding)

    def _extract_comment_lines(self, text: str | PySequence[str]) -> list[str]:
        if isinstance(text, str):
            return text.splitlines() if text else [""]
        if isinstance(text, PySequence):
            return list(text) if len(text) > 0 else [""]
        raise TypeError("Unsupported type", str(type(text)))

    def _write_line_comment(self, elem: core.LineComment) -> None:
        """
        Writes line comment
        """
        self._write_comment_padding(elem)
        border_col = self.column
        margin_str = " " * elem.margin
        lines = self._extract_comment_lines(elem.text)
        for i, line in enumerate(lines):
            if i > 0:
                self._eol()
                self._write(" " * border_col)
            self._write(f"//{margin_str}{line}")

    def _write_block_comment(self, elem: core.BlockComment) -> None:
        """
        Writes block comment
        """
        self._write_comment_padding(elem)
        border_col = self.column
        lines = self._extract_comment_lines(elem.text)
        if elem.width == 0:
            margin_str = " " * elem.margin
            if len(lines) == 1:
                self._write(f"/*{margin_str}{lines[0]}{margin_str}*/")
            else:
                text_col = border_col + 2 + elem.margin
                cont_prefix = " " * text_col
                self._write_line(f"/*{margin_str}{elem.line_start}{lines[0]}")
                for line in lines[1:-1]:
                    self._write_line(f"{cont_prefix}{elem.line_start}{line}")
                self._write(f"{cont_prefix}{elem.line_start}{lines[-1]}{margin_str}*/")
        else:
            line_prefix = " " * border_col
            self._write_line(f"/{'*'*elem.width}")
            for line in lines:
                inner = f"{line_prefix}{elem.line_start}{line}"
                self._write_line(inner if line else inner.rstrip(" "))
            self._write_line(f"{line_prefix}{'*'*(elem.width+1)}/")

    def _write_trailing_comment(self, comment: core.Comment | None) -> None:
        if comment is None:
            return
        if isinstance(comment, core.LineComment):
            self._write_line_comment(comment)
        elif isinstance(comment, core.BlockComment):
            self._write_block_comment(comment)
        else:
            raise NotImplementedError(str(type(comment)))

    def _write_declaration(self, elem: core.Declaration) -> None:
        """
        Declares type, typedef, variable or function
        """
        if isinstance(elem.element, core.Type):
            self._write_type_declaration(elem.element)
        elif isinstance(elem.element, core.TypeDef):
            self._write_typedef_declaration(elem.element)
        elif isinstance(elem.element, core.Struct):
            self._write_struct_declaration(elem.element)
        elif isinstance(elem.element, core.Union):
            self._write_union_declaration(elem.element)
        elif isinstance(elem.element, core.Enum):
            self._write_enum_declaration(elem.element)
        elif isinstance(elem.element, core.FunctionPointer):
            self._write_function_pointer_declaration(elem.element)
        elif isinstance(elem.element, core.Variable):
            self._write_variable_declaration(elem.element)
        elif isinstance(elem.element, core.Function):
            self._write_function_declaration(elem.element)
            if elem.body is not None:
                if self.style.brace_wrapping.after_function:
                    self._eol()
                    self._start_line()
                    self._write_block(elem.body)
                else:
                    self._write(" ")
                    self._write_block(elem.body)
        else:
            raise NotImplementedError(str(type(elem.element)))
        if elem.init_value is not None:
            if isinstance(elem.init_value, core.StringLiteral) and elem.init_value.multiline:
                self._write(" =")
                self._eol()
                self._indent()
                self._start_line()
                self._write_string_literal(elem.init_value)
                self._dedent()
            else:
                self._write(" = ")
                self._write_initializer(elem.init_value)

    def _write_multi_declaration(self, elem: core.MultiDeclaration) -> None:
        """
        Writes a multi-variable declaration sharing a common base type
        """
        for i, decl in enumerate(elem.declarations):
            if i == 0:
                self._write_declaration(decl)
            else:
                self._write(", ")
                assert isinstance(decl.element, core.Variable)
                self._write_secondary_variable_declarator(decl.element)
                if decl.init_value is not None:
                    self._write(" = ")
                    self._write_initializer(decl.init_value)

    def _write_secondary_variable_declarator(self, elem: core.Variable) -> None:
        result = ""
        if elem.pointer:
            stars = "*" * elem.pointer
            quals = self._format_qualifiers(
                _Qualifiers(elem.const, elem.volatile, elem.atomic, elem.restrict)
            )
            if quals:
                if self.style.space_around_pointer_qualifiers == c_style.SpaceLocation.DEFAULT:
                    if self.style.pointer_alignment == c_style.Alignment.RIGHT:
                        result += f"{stars}{quals} "
                    else:
                        result += f"{stars} {quals} "
                else:
                    raise NotImplementedError("Only default space location supported for pointer qualifiers")
            else:
                if self.style.pointer_alignment == c_style.Alignment.MIDDLE:
                    result += f"{stars} "
                else:
                    result += stars
        result += elem.name
        result += self._format_array_suffix(elem.array)
        self._write(result)

    def _write_empty_initializer(self) -> None:
        """
        Writes an empty aggregate initializer according to the target C standard.
        """
        if self.style.standard >= c_style.CStd.C23:
            self._write("{}")
        elif self.style.initializer_brace_spaces:
            self._write("{ 0 }")
        else:
            self._write("{0}")

    def _write_initializer(self, value: Any) -> None:
        """
        Writes initializer
        """
        pad = " " if self.style.initializer_brace_spaces else ""
        if isinstance(value, list):
            if len(value) == 0:
                self._write_empty_initializer()
                return
            self._write("{" + pad)
            for i, member in enumerate(value):
                if i > 0:
                    self._write(", ")
                self._write_initializer(member)
            self._write(pad + "}")
        elif isinstance(value, dict):
            if len(value) == 0:
                self._write_empty_initializer()
                return
            self._write("{" + pad)
            eq_sep = " = " if self.style.designated_initializer_spaces else "="
            for i, (key, member) in enumerate(value.items()):
                if i > 0:
                    self._write(", ")
                self._write(f".{key}{eq_sep}")
                self._write_initializer(member)
            self._write(pad + "}")
        else:
            self._write_initializer_member(value)

    def _build_init_lines(self, elem: core.Initializer) -> list[_InitLine]:
        lines: list[_InitLine] = []
        chunk: list[tuple[str | None, Any]] = []
        limit = elem.items_per_line

        def flush_chunk() -> None:
            if chunk:
                lines.append(_InitLine(list(chunk)))
                chunk.clear()

        for item in elem.items:
            if isinstance(item, core.InitializerRow):
                flush_chunk()
                lines.append(_InitLine([(None, val) for val in item.values], comment=item.comment))
            elif isinstance(item, core.InitializerEntry):
                if limit is not None and item.designator is None and item.comment is None:
                    chunk.append((None, item.value))
                    if len(chunk) >= limit:
                        flush_chunk()
                else:
                    flush_chunk()
                    lines.append(_InitLine([(item.designator, item.value)], comment=item.comment))
            elif limit is not None:
                chunk.append((None, item))
                if len(chunk) >= limit:
                    flush_chunk()
            else:
                lines.append(_InitLine([(None, item)]))
        flush_chunk()
        return lines

    def _write_init_line_entries(
        self,
        entries: list[tuple[str | None, Any]],
        space_around_equals: bool,
    ) -> None:
        eq_sep = " = " if space_around_equals else "="
        for idx, (designator, val) in enumerate(entries):
            if idx > 0:
                self._write(", ")
            if designator is not None:
                self._write(f"{designator}{eq_sep}")
            self._write_initializer(val)

    def _write_formatted_initializer(self, elem: core.Initializer) -> None:
        if len(elem.items) == 0:
            self._write_empty_initializer()
            return
        lines = self._build_init_lines(elem)
        has_line_comment = any(isinstance(line.comment, core.LineComment) for line in lines)
        if not (elem.multiline or has_line_comment):
            pad = " " if self.style.initializer_brace_spaces else ""
            self._write("{" + pad)
            for idx, line in enumerate(lines):
                if idx > 0:
                    self._write(", ")
                self._write_init_line_entries(line.entries, elem.space_around_equals)
                if isinstance(line.comment, core.BlockComment):
                    self._write_block_comment(line.comment)
            self._write(pad + "}")
            return

        self._write("{")
        self._eol()
        self._indent()
        num_lines = len(lines)
        for idx, line in enumerate(lines):
            is_last = idx == num_lines - 1
            self._start_line()
            self._write_init_line_entries(line.entries, elem.space_around_equals)
            if not is_last or elem.trailing_comma:
                self._write(",")
            self._write_trailing_comment(line.comment)
            self._eol()
        self._dedent()
        self._start_line()
        self._write("}")

    def _write_initializer_member(self, value: Any) -> None:
        """
        Writes initializer member
        """
        if isinstance(value, bool):
            self._write("true" if value else "false")
        elif isinstance(value, (int, float)):
            self._write(str(value))
        elif isinstance(value, str):
            self._write(value)
        elif isinstance(value, core.Element):
            self._write_element(value)
        else:
            raise NotImplementedError(str(type(value)))

    def _write_base_type(self, elem: core.Type) -> None:
        """
        Writes name of type
        """
        if isinstance(elem.base_type, str):
            self._write(elem.base_type)
        elif isinstance(elem.base_type, core.Type):
            self._write_base_type(elem.base_type)
        else:
            self._write_data_type_ref(elem.base_type)

    def _write_type_declaration(self, elem: core.Type) -> None:
        """
        Writes type declaration
        """
        self._write(self._format_type(elem))

    def _split_qualifiers(self, quals: _Qualifiers) -> tuple[str, str]:
        pre_parts: list[str] = []
        post_parts: list[str] = []
        seen_type = False
        handled = {"const": False, "volatile": False, "_Atomic": False}
        for qualifier in self.style.type_qualifier_order:
            if qualifier == "type":
                seen_type = True
            elif qualifier == "const":
                handled["const"] = True
                if quals.const:
                    (post_parts if seen_type else pre_parts).append("const")
            elif qualifier == "volatile":
                handled["volatile"] = True
                if quals.volatile:
                    (post_parts if seen_type else pre_parts).append("volatile")
            elif qualifier == "_Atomic":
                handled["_Atomic"] = True
                if quals.atomic:
                    (post_parts if seen_type else pre_parts).append("_Atomic")
        if quals.const and not handled["const"]:
            raise RuntimeError("Used qualifier 'const' not part of selected qualifier_order list")
        if quals.volatile and not handled["volatile"]:
            raise RuntimeError("Used qualifier 'volatile' not part of selected qualifier_order list")
        if quals.atomic and not handled["_Atomic"]:
            is_east = len(self.style.type_qualifier_order) > 0 and self.style.type_qualifier_order[0] == "type"
            (post_parts if is_east else pre_parts).append("_Atomic")
        if quals.restrict:
            post_parts.append("restrict")
        return " ".join(pre_parts), " ".join(post_parts)

    def _format_qualifiers(self, quals: _Qualifiers) -> str:
        pre, post = self._split_qualifiers(quals)
        return " ".join(part for part in (pre, post) if part)

    def _format_array_suffix(self, array: core.ArraySpec) -> str:
        if array is None:
            return ""
        if isinstance(array, (int, str)):
            return f"[{array}]"
        if len(array) == 0:
            return "[]"
        return "".join("[]" if dim is None or dim == "" else f"[{dim}]" for dim in array)

    def _write_data_type_ref(self, data_type: core.DataType | core.Declaration) -> None:
        if isinstance(data_type, core.Type):
            self._write_type_declaration(data_type)
        elif isinstance(data_type, core.Struct):
            self._write_struct_usage(data_type)
        elif isinstance(data_type, core.Union):
            self._write_union_usage(data_type)
        elif isinstance(data_type, core.Enum):
            self._write_enum_usage(data_type)
        elif isinstance(data_type, core.Declaration):
            self._write_declaration(data_type)
        elif isinstance(data_type, core.TypeDef):
            self._write_typedef_usage(data_type)
        else:
            raise NotImplementedError(str(type(data_type)))

    @staticmethod
    def _ends_with_pointer(base_type: core.DataType | core.Declaration) -> bool:
        return isinstance(base_type, core.Type) and base_type.pointer > 0 and not base_type.restrict

    def _format_pointer_and_name(self,
                                 base_type: core.DataType | core.Declaration,
                                 name: str,
                                 quals: _Qualifiers,
                                 pointer: int,
                                 array: core.ArraySpec,
                                 bit_width: int | None = None) -> str:
        result = ""
        base_ends_with_ptr = self._ends_with_pointer(base_type)
        if pointer:
            stars = "*" * pointer
            quals_str = self._format_qualifiers(quals)
            if quals_str:
                if self.style.space_around_pointer_qualifiers != c_style.SpaceLocation.DEFAULT:
                    raise NotImplementedError("Only default space location supported for pointer qualifiers")
                if self.style.pointer_alignment == c_style.Alignment.LEFT:
                    result += f"{stars} {quals_str} "
                elif self.style.pointer_alignment == c_style.Alignment.RIGHT:
                    result += f"{stars}{quals_str} " if base_ends_with_ptr else f" {stars}{quals_str} "
                elif self.style.pointer_alignment == c_style.Alignment.MIDDLE:
                    result += f"{stars} {quals_str} " if base_ends_with_ptr else f" {stars} {quals_str} "
                else:
                    raise ValueError(self.style.pointer_alignment)
            else:
                if self.style.pointer_alignment == c_style.Alignment.LEFT:
                    result += f"{stars} "
                elif self.style.pointer_alignment == c_style.Alignment.RIGHT:
                    result += stars if base_ends_with_ptr else f" {stars}"
                elif self.style.pointer_alignment == c_style.Alignment.MIDDLE:
                    result += f"{stars} " if base_ends_with_ptr else f" {stars} "
                else:
                    raise ValueError(self.style.pointer_alignment)
        elif not (base_ends_with_ptr and self.style.pointer_alignment == c_style.Alignment.RIGHT):
            result += " "
        result += name
        result += self._format_array_suffix(array)
        if bit_width is not None:
            result += f" : {bit_width}"
        return result

    def _write_declarator(self,
                          base_type: core.DataType | core.Declaration,
                          name: str,
                          quals: _Qualifiers,
                          pointer: int,
                          array: core.ArraySpec,
                          bit_width: int | None = None) -> None:
        if isinstance(base_type, core.FunctionPointer):
            self._write_function_pointer_declaration(
                base_type,
                name=name,
                extra_quals=quals,
                extra_pointer=pointer,
                extra_array=array,
            )
            return
        if not pointer and isinstance(base_type, core.Type) and base_type.pointer == 0:
            effective_type = (
                core.Type(
                    base_type.base_type,
                    const=base_type.const or quals.const,
                    volatile=base_type.volatile or quals.volatile,
                    array=base_type.array,
                    restrict=base_type.restrict or quals.restrict,
                    atomic=base_type.atomic or quals.atomic,
                )
                if quals.any()
                else base_type
            )
            self._write_type_declaration(effective_type)
            self._write(self._format_pointer_and_name(effective_type, name, _Qualifiers(), 0, array, bit_width))
            return
        post_quals = ""
        if not pointer:
            extra_quals = _Qualifiers(
                const=quals.const and not (isinstance(base_type, core.Type) and base_type.const),
                volatile=quals.volatile and not (isinstance(base_type, core.Type) and base_type.volatile),
                atomic=quals.atomic and not (isinstance(base_type, core.Type) and base_type.atomic),
                restrict=quals.restrict and not (isinstance(base_type, core.Type) and base_type.restrict),
            )
            pre_quals, post_quals = self._split_qualifiers(extra_quals)
            if pre_quals:
                self._write(f"{pre_quals} ")
        self._write_data_type_ref(base_type)
        if post_quals:
            base_ptr_right = (
                self._ends_with_pointer(base_type)
                and self.style.pointer_alignment == c_style.Alignment.RIGHT
            )
            self._write(f"{post_quals} " if base_ptr_right else f" {post_quals}")
        self._write(self._format_pointer_and_name(base_type, name, quals, pointer, array, bit_width))

    def _format_nested_pointer_type(self, elem: core.Type, inner_type: core.Type) -> str:
        inner = self._format_type(inner_type)
        inner_ends_with_ptr = not inner_type.restrict
        quals = self._format_qualifiers(
            _Qualifiers(const=elem.const, volatile=elem.volatile, atomic=elem.atomic, restrict=elem.restrict)
        )
        stars = "*" * elem.pointer
        if not quals:
            if not stars:
                return inner
            if self.style.pointer_alignment == c_style.Alignment.LEFT:
                return f"{inner}{stars}"
            return f"{inner}{stars}" if inner_ends_with_ptr else f"{inner} {stars}"
        if self.style.pointer_alignment == c_style.Alignment.LEFT:
            return f"{inner} {quals}{stars}"
        if self.style.pointer_alignment == c_style.Alignment.RIGHT:
            prefix = f"{inner}{quals}" if inner_ends_with_ptr else f"{inner} {quals}"
            return f"{prefix} {stars}" if stars else prefix
        if self.style.pointer_alignment == c_style.Alignment.MIDDLE:
            return f"{inner} {quals} {stars}" if stars else f"{inner} {quals}"
        raise ValueError(self.style.pointer_alignment)

    def _format_base_type_name(self, base: str | core.DataType) -> str:
        if isinstance(base, str):
            result = base
        elif isinstance(base, core.Type):
            result = self._format_type(base)
        elif isinstance(base, core.TypeDef):
            if not base.name:
                raise ValueError("Typedef without name detected")
            result = base.name
        elif isinstance(base, core.Struct):
            if not base.name:
                raise ValueError("struct doesn't have a name. Did you mean to use a declaration?")
            result = f"struct {base.name}"
        elif isinstance(base, core.Union):
            if not base.name:
                raise ValueError("union doesn't have a name. Did you mean to use a declaration?")
            result = f"union {base.name}"
        elif isinstance(base, core.Enum):
            if not base.name:
                raise ValueError("enum doesn't have a name. Did you mean to use a declaration?")
            result = f"enum {base.name}"
        else:
            raise NotImplementedError(str(type(base)))
        return result

    def _format_type(self, elem: core.Type) -> str:
        if isinstance(elem.base_type, core.Type) and elem.base_type.pointer > 0:
            return self._format_nested_pointer_type(elem, elem.base_type)

        pre_quals, post_quals = self._split_qualifiers(
            _Qualifiers(const=elem.const, volatile=elem.volatile, atomic=elem.atomic)
        )
        base_name = self._format_base_type_name(elem.base_type)
        result = " ".join(part for part in (pre_quals, base_name, post_quals) if part)
        if elem.pointer:
            stars = "*" * elem.pointer
            if elem.restrict:
                if self.style.pointer_alignment == c_style.Alignment.LEFT:
                    result += f"{stars} restrict"
                elif self.style.pointer_alignment == c_style.Alignment.RIGHT:
                    result += f" {stars}restrict"
                elif self.style.pointer_alignment == c_style.Alignment.MIDDLE:
                    result += f" {stars} restrict"
                else:
                    raise ValueError(self.style.pointer_alignment)
            elif self.style.pointer_alignment == c_style.Alignment.LEFT:
                result += stars
            elif self.style.pointer_alignment in (c_style.Alignment.RIGHT, c_style.Alignment.MIDDLE):
                result += f" {stars}"
        return result

    def _write_variable_usage(self, elem: core.Variable) -> None:
        """
        Writes variable usage
        """
        self._write(elem.name)

    def _write_attribute_args(self, args: list[Any]) -> None:
        for i, arg in enumerate(args):
            if i > 0:
                self._write(", ")
            if isinstance(arg, core.Element):
                self._write_element(arg)
            else:
                self._write(str(arg))

    def _write_attribute(self, elem: core.Attribute) -> None:
        """
        Writes a C23 or GCC/Clang attribute according to its syntax and target C standard.
        """
        use_c23 = (
            elem.syntax == "c23"
            or (elem.syntax == "portable" and self.style.standard >= c_style.CStd.C23)
        )
        if use_c23:
            self._write(f"[[{elem.name}")
            if elem.args:
                self._write("(")
                self._write_attribute_args(elem.args)
                self._write(")")
            self._write("]]")
        else:
            name = elem.gcc_name if elem.gcc_name is not None else elem.name
            args = elem.gcc_args if elem.gcc_args is not None else elem.args
            self._write(f"__attribute__(({name}")
            if args:
                self._write("(")
                self._write_attribute_args(args)
                self._write(")")
            self._write("))")

    def _write_attributes(self, attributes: list[core.Attribute]) -> None:
        for attr in attributes:
            self._write_attribute(attr)
            self._write(" ")

    def _write_aggregate_header(self, keyword: str, name: str | None, attributes: list[core.Attribute]) -> None:
        self._write(keyword)
        for attr in attributes:
            self._write(" ")
            self._write_attribute(attr)
        if name:
            self._write(f" {name}")

    def _write_variable_storage_classes(self, elem: core.Variable) -> None:
        if elem.static:
            self._write("static ")
        if elem.extern:
            self._write("extern ")
        if elem.register:
            self._write("register ")
        if elem.thread_local:
            if self.style.standard >= c_style.CStd.C23:
                self._write("thread_local ")
            else:
                self._write("_Thread_local ")

    def _write_variable_declaration(self, elem: core.Variable) -> None:
        """
        Writes variable declaration
        """
        self._write_attributes(elem.attributes)
        self._write_variable_storage_classes(elem)
        self._write_declarator(
            elem.data_type,
            elem.name,
            _Qualifiers(elem.const, elem.volatile, elem.atomic, elem.restrict),
            elem.pointer,
            elem.array,
        )

    def _write_typedef_usage(self, elem: core.TypeDef) -> None:
        """
        Writes typedef usage
        """
        if not elem.name:
            raise ValueError("Typedef without name detected")
        self._write(elem.name)

    def _write_typedef_declaration(self, elem: core.TypeDef) -> None:
        """
        Writes typedef declaration
        """
        assert elem.name is not None
        self._write_attributes(elem.attributes)
        self._write("typedef ")
        self._write_declarator(
            elem.base_type,
            elem.name,
            _Qualifiers(elem.const, elem.volatile, elem.atomic, elem.restrict),
            elem.pointer,
            elem.array,
        )

    def _write_function_pointer_usage(self, elem: core.FunctionPointer) -> None:
        """
        Writes function pointer identifier name
        """
        if not elem.name:
            raise ValueError("FunctionPointer without name detected")
        self._write(elem.name)

    def _write_function_pointer_declaration(self,
                                            elem: core.FunctionPointer,
                                            name: str | None = None,
                                            extra_quals: _Qualifiers = _Qualifiers(),
                                            extra_pointer: int = 0,
                                            extra_array: core.ArraySpec = None) -> None:
        """
        Writes function pointer declaration
        """
        decl_name = name if name is not None else elem.name
        if not decl_name:
            raise ValueError("FunctionPointer declaration requires a name")
        self._write_data_type_ref(elem.return_type)
        ret_ends_with_ptr = self._ends_with_pointer(elem.return_type)
        if not (ret_ends_with_ptr and self.style.pointer_alignment == c_style.Alignment.RIGHT):
            self._write(" ")
        stars = "*" * (1 + extra_pointer)
        quals = self._format_qualifiers(
            _Qualifiers(
                const=elem.const or extra_quals.const,
                volatile=elem.volatile or extra_quals.volatile,
                atomic=extra_quals.atomic,
                restrict=extra_quals.restrict,
            )
        )
        arr_str = self._format_array_suffix(extra_array if extra_array is not None else elem.array)
        if quals:
            if self.style.pointer_alignment == c_style.Alignment.RIGHT:
                self._write(f"({stars}{quals} {decl_name}{arr_str})(")
            else:
                self._write(f"({stars} {quals} {decl_name}{arr_str})(")
        else:
            self._write(f"({stars}{decl_name}{arr_str})(")
        self._write_param_list(elem.params, elem.variadic)
        self._write(")")

    def _write_param_list(self,
                          params: list[core.Variable | core.FunctionPointer],
                          variadic: bool) -> None:
        if len(params):
            for i, param in enumerate(params):
                if i:
                    self._write(", ")
                if isinstance(param, core.Variable):
                    self._write_variable_declaration(param)
                else:
                    self._write_function_pointer_declaration(param)
            if variadic:
                self._write(", ...")
        elif variadic:
            self._write("...")
        else:
            self._write("void")

    def _write_function_usage(self, elem: core.Function) -> None:
        """
        Writes function usage (name of the function)
        """
        if not elem.name:
            raise ValueError("Function with no name detected")
        self._write(elem.name)

    def _write_function_declaration(self, elem: core.Function) -> None:
        """
        Writes function declaration
        """
        self._write_attributes(elem.attributes)
        if elem.extern:
            self._write("extern ")
        if elem.static:
            self._write("static ")
        if elem.inline:
            self._write("inline ")
        self._write_data_type_ref(elem.return_type)
        ret_ends_with_ptr = self._ends_with_pointer(elem.return_type)
        if ret_ends_with_ptr and self.style.pointer_alignment == c_style.Alignment.RIGHT:
            self._write(f"{elem.name}(")
        else:
            self._write(f" {elem.name}(")
        self._write_param_list(elem.params, elem.variadic)
        self._write(")")

    def _write_block(self, elem: core.Sequence) -> None:
        """
        Writes a brace-enclosed block sequence
        """
        self._write_starting_brace()
        if len(elem.elements):
            self._indent()
            self._write_sequence(elem)
            self._dedent()
            self._write_ending_brace()
        else:
            if self.style.short_functions_on_single_line in (c_style.ShortFunction.EMPTY,
                                                             c_style.ShortFunction.INLINE):
                self._write("}")
                self._eol()
            else:
                self._write_ending_brace()

    def _write_starting_brace(self) -> None:
        self._write("{")
        self._eol()

    def _write_ending_brace(self) -> None:
        self._start_line()
        self._write("}")
        self._eol()

    def _write_static_assert(self, elem: core.StaticAssert) -> None:
        is_c23 = self.style.standard >= c_style.CStd.C23
        keyword = "static_assert" if is_c23 else "_Static_assert"
        self._write(f"{keyword}(")
        self._write_expression(elem.condition)
        if elem.message is not None:
            self._write(", ")
            self._write_string_literal(elem.message)
        elif not is_c23:
            self._write(', ""')
        self._write(");")

    def _write_statement(self, elem: core.Statement) -> None:
        if isinstance(elem, core.GotoStatement):
            self._write(f"goto {elem.label};")
            return
        if isinstance(elem, core.StaticAssert):
            self._write_static_assert(elem)
            return
        assert len(elem.parts) != 0
        if len(elem.parts) > 1:
            for i, part in enumerate(elem.parts):
                if i:
                    self._write(", ")
                self._write_expression(part)
        else:
            self._write_expression(elem.parts[0])
        self._write(";")

    def _write_expression(self, elem: Any) -> None:
        if isinstance(elem, str):
            self._write(elem)
        else:
            self._write_element(elem)

    def _write_if_statement(self, elem: core.IfStatement) -> None:
        if len(elem.branches) == 0:
            raise ValueError("IfStatement has no branches")
        num_conditions = len(elem.conditions)
        num_branches = len(elem.branches)
        for i, branch in enumerate(elem.branches):
            is_last = i == (num_branches - 1)
            if i == 0:
                self._write("if (")
                self._write_condition(elem.conditions[0])
                self._write(")")
            elif i < num_conditions:
                self._write("else if (")
                self._write_condition(elem.conditions[i])
                self._write(")")
            else:
                self._write("else")

            if isinstance(branch, core.Sequence):
                if self.style.brace_wrapping.after_control_statement:
                    self._eol()
                    self._start_line()
                    self._write("{")
                    self._eol()
                else:
                    self._write(" {")
                    self._eol()
                if len(branch.elements):
                    self._indent()
                    self._write_sequence(branch)
                    self._dedent()
                self._start_line()
                self._write("}")
                if is_last or self.style.brace_wrapping.before_else:
                    self._eol()
                    if not is_last:
                        self._start_line()
                else:
                    self._write(" ")
            elif isinstance(branch, core.Statement):
                self._write(" ")
                self._write_statement(branch)
                self._eol()
                if not is_last:
                    self._start_line()
            else:
                raise NotImplementedError(str(type(branch)))

    def _write_condition(self, cond: Any) -> None:
        if isinstance(cond, core.Sequence):
            for i, part in enumerate(cond.elements):
                if i > 0:
                    self._write(" ")
                self._write_expression(part)
        elif isinstance(cond, list):
            for i, part in enumerate(cond):
                if i > 0:
                    self._write(" ")
                self._write_expression(part)
        else:
            self._write_expression(cond)

    def _write_assignment(self, elem: core.Assignment) -> None:
        self._write_expression(elem.lhs)
        self._write(" = ")
        self._write_expression(elem.rhs)

    def _write_string_literal(self, elem: core.StringLiteral) -> None:
        if elem.multiline:
            for idx, seg in enumerate(elem.segments):
                if idx > 0:
                    self._eol()
                    self._start_line()
                self._write(f'"{seg}"')
        else:
            self._write(" ".join(f'"{seg}"' for seg in elem.segments))

    def _write_func_return(self, elem: core.FunctionReturn) -> None:
        if elem.expression is None:
            self._write("return")
        else:
            self._write("return ")
            self._write_expression(elem.expression)

    def _write_named_label(self, elem: core.NamedLabel) -> None:
        self._write(f"{elem.name}:")

    def _write_switch_label(self, elem: core.SwitchLabel) -> None:
        self._write("case ")
        self._write_expression(elem.value)
        self._write(":")

    def _write_switch_default(self, elem: core.SwitchDefault) -> None:  # pylint: disable=unused-argument
        self._write("default:")

    def _write_switch_statement(self, elem: core.SwitchStatement) -> None:
        self._write("switch (")
        self._write_expression(elem.expression)
        self._write(")")
        if isinstance(elem.body, core.Sequence):
            if self.style.brace_wrapping.after_control_statement:
                self._eol()
                self._start_line()
                self._write("{")
                self._eol()
            else:
                self._write(" {")
                self._eol()
            if len(elem.body.elements):
                self._indent()
                if self.style.indent_case_labels:
                    self._indent()
                self._write_sequence(elem.body)
                if self.style.indent_case_labels:
                    self._dedent()
                self._dedent()
            self._start_line()
            self._write("}")
            self._eol()
        elif isinstance(elem.body, core.Statement):
            self._write(" ")
            self._write_statement(elem.body)
            self._eol()
        else:
            raise NotImplementedError(str(type(elem.body)))

    def _write_loop_body(self, body: core.Statement | core.Sequence) -> None:
        if isinstance(body, core.Sequence):
            if self.style.brace_wrapping.after_control_statement:
                self._eol()
                self._start_line()
                self._write("{")
                self._eol()
            else:
                self._write(" {")
                self._eol()
            if len(body.elements):
                self._indent()
                self._write_sequence(body)
                self._dedent()
            self._start_line()
            self._write("}")
            self._eol()
        elif isinstance(body, core.Statement):
            self._write(" ")
            self._write_statement(body)
            self._eol()
        else:
            raise NotImplementedError(str(type(body)))

    def _write_while_statement(self, elem: core.WhileStatement) -> None:
        self._write("while (")
        self._write_condition(elem.condition)
        self._write(")")
        self._write_loop_body(elem.body)

    def _write_do_while_statement(self, elem: core.DoWhileStatement) -> None:
        self._write("do")
        if isinstance(elem.body, core.Sequence):
            if self.style.brace_wrapping.after_control_statement:
                self._eol()
                self._start_line()
                self._write("{")
                self._eol()
            else:
                self._write(" {")
                self._eol()
            if len(elem.body.elements):
                self._indent()
                self._write_sequence(elem.body)
                self._dedent()
            self._start_line()
            self._write("}")
        elif isinstance(elem.body, core.Statement):
            self._write(" ")
            self._write_statement(elem.body)
        else:
            raise NotImplementedError(str(type(elem.body)))

        if self.style.brace_wrapping.before_while:
            self._eol()
            self._start_line()
            self._write("while (")
        else:
            self._write(" while (")
        self._write_condition(elem.condition)
        self._write(");")
        self._eol()

    def _write_for_statement(self, elem: core.ForStatement) -> None:
        self._write("for (")
        if elem.init is not None:
            self._write_for_clause(elem.init)
        self._write(";")
        if elem.condition is not None:
            self._write(" ")
            self._write_condition(elem.condition)
        self._write(";")
        if elem.update is not None:
            self._write(" ")
            self._write_for_clause(elem.update)
        self._write(")")
        self._write_loop_body(elem.body)

    def _write_for_clause(self, clause: Any) -> None:
        if isinstance(clause, core.Sequence):
            for i, part in enumerate(clause.elements):
                if i > 0:
                    self._write(", ")
                self._write_expression(part)
        elif isinstance(clause, list):
            for i, part in enumerate(clause):
                if i > 0:
                    self._write(", ")
                self._write_expression(part)
        else:
            self._write_expression(clause)

    def _write_func_call(self, elem: core.FunctionCall) -> None:
        self._write(f"{elem.name}(")
        for i, arg in enumerate(elem.args):
            if i:
                self._write(", ")
            self._write_expression(arg)
        self._write(")")

    def _write_struct_usage(self, elem: core.Struct) -> None:
        """
        Writes struct usage
        """
        if not elem.name:
            raise ValueError("struct doesn't have a name. Did you mean to use a declaration?")
        self._write(f"struct {elem.name}")

    def _write_struct_declaration(self, elem: core.Struct) -> None:
        """
        Writes struct declaration
        """
        self._write_aggregate_header("struct", elem.name, elem.attributes)
        if self.style.brace_wrapping.after_struct:
            self._eol()
            self._start_line()
            self._write("{")
            self._eol()
        else:
            self._write(" {")
            self._eol()
        if len(elem.members):
            self._indent()
        for member in elem.members:
            self._start_line()
            if isinstance(member, core.StaticAssert):
                self._write_static_assert(member)
            else:
                self._write_struct_member(member)
                self._write(";")
                if isinstance(member, core.StructMember):
                    self._write_trailing_comment(member.comment)
            self._eol()
        if len(elem.members):
            self._dedent()
        self._start_line()
        self._write("}")

    def _write_union_usage(self, elem: core.Union) -> None:
        """
        Writes union usage
        """
        if not elem.name:
            raise ValueError("union doesn't have a name. Did you mean to use a declaration?")
        self._write(f"union {elem.name}")

    def _write_union_declaration(self, elem: core.Union) -> None:
        """
        Writes union declaration
        """
        self._write_aggregate_header("union", elem.name, elem.attributes)
        if self.style.brace_wrapping.after_union:
            self._eol()
            self._start_line()
            self._write("{")
            self._eol()
        else:
            self._write(" {")
            self._eol()
        if len(elem.members):
            self._indent()
        for member in elem.members:
            self._start_line()
            if isinstance(member, core.StaticAssert):
                self._write_static_assert(member)
            else:
                self._write_struct_member(member)
                self._write(";")
                if isinstance(member, core.StructMember):
                    self._write_trailing_comment(member.comment)
            self._eol()
        if len(elem.members):
            self._dedent()
        self._start_line()
        self._write("}")

    def _write_enum_usage(self, elem: core.Enum) -> None:
        """
        Writes enum usage
        """
        if not elem.name:
            raise ValueError("enum doesn't have a name. Did you mean to use a declaration?")
        self._write(f"enum {elem.name}")

    def _write_enum_member_usage(self, elem: core.EnumMember) -> None:
        """
        Writes enum member usage
        """
        self._write(elem.full_name)

    def _write_enum_declaration(self, elem: core.Enum) -> None:
        """
        Writes enum declaration
        """
        self._write_aggregate_header("enum", elem.name, elem.attributes)
        if self.style.brace_wrapping.after_enum:
            self._eol()
            self._start_line()
            self._write("{")
            self._eol()
        else:
            self._write(" {")
            self._eol()
        num_members = len(elem.members)
        if num_members:
            self._indent()
        for i, member in enumerate(elem.members):
            self._start_line()
            self._write_enum_member_declaration(member)
            if i < num_members - 1:
                self._write(",")
            self._write_trailing_comment(member.comment)
            self._eol()
        if num_members:
            self._dedent()
        self._start_line()
        self._write("}")

    def _write_enum_member_declaration(self, elem: core.EnumMember) -> None:
        """
        Writes enum member inside an enum declaration
        """
        self._write(elem.full_name)
        if elem.value is not None:
            self._write(" = ")
            self._write_expression(elem.value)

    def _write_struct_member(self, elem: core.StructMember | core.FunctionPointer) -> None:
        """
        Writes struct or union member
        """
        if isinstance(elem, core.FunctionPointer):
            self._write_function_pointer_declaration(elem)
            return
        self._write_attributes(elem.attributes)
        self._write_declarator(
            elem.data_type,
            elem.name,
            _Qualifiers(elem.const, elem.volatile, elem.atomic, elem.restrict),
            elem.pointer,
            elem.array,
            elem.bit_width,
        )

# Preprocessor directives

    def _write_directive(self, elem: core.Directive) -> None:
        current_depth = sum(self._pp_stack)
        if isinstance(elem, (core.IfDirective, core.IfdefDirective, core.IfndefDirective)):
            depth = current_depth
            if isinstance(elem, core.IfndefDirective) and self._next_ifndef_is_guard:
                self._pp_stack.append(0)
                self._next_ifndef_is_guard = False
            else:
                self._pp_stack.append(1)
        elif isinstance(elem, (core.ElifDirective, core.ElifdefDirective, core.ElifndefDirective, core.ElseDirective)):
            top_step = self._pp_stack[-1] if self._pp_stack else 0
            depth = max(0, current_depth - top_step)
        elif isinstance(elem, core.EndifDirective):
            top_step = self._pp_stack.pop() if self._pp_stack else 0
            depth = max(0, current_depth - top_step)
        else:
            depth = current_depth

        pp_width = self.indent_width if self.style.pp_indent_width < 0 else self.style.pp_indent_width
        spaces = " " * (depth * pp_width)

        if isinstance(elem, core.DefineDirective):
            define_lines: list[str] | None = None
            if elem.right_elem is not None:
                sub_writer = Writer(self.style)
                rendered = sub_writer.write_str(elem.right_elem)
                if isinstance(elem.right_elem, core.DoWhileStatement) and rendered.endswith(";"):
                    rendered = rendered[:-1]
                define_lines = rendered.splitlines() if rendered else [""]
            elif elem.right_lines is not None and len(elem.right_lines) > 1:
                define_lines = elem.right_lines

            if define_lines is not None:
                self._write_define_lines(elem.signature, define_lines, spaces)
                return

        self._write_pp_line(elem.text, spaces)

    def _write_pp_line(self, text: str, spaces: str) -> None:
        if self.style.indent_pp_directives == c_style.PPDirectiveIndent.AFTER_HASH:
            self._write(f"#{spaces}{text}")
        elif self.style.indent_pp_directives == c_style.PPDirectiveIndent.BEFORE_HASH:
            self._write(f"{spaces}#{text}")
        else:
            self._write(f"#{text}")

    def _write_define_lines(self, signature: str, lines: list[str], spaces: str) -> None:
        if len(lines) == 1:
            self._write_pp_line(f"define {signature} {lines[0]}", spaces)
            return
        self._write_pp_line(f"define {signature} \\", spaces)
        cont_indent = self.indentation_char * self.indent_width
        for idx, line in enumerate(lines):
            self._eol()
            suffix = " \\" if idx < len(lines) - 1 else ""
            self._write(f"{cont_indent}{line}{suffix}")

    def _write_extern(self, elem: core.Extern) -> None:
        self._write(f'extern "{elem.language}"')
        if elem.body is not None:
            if self.style.brace_wrapping.after_extern_block:
                self._eol()
                self._start_line()
                self._write_block(elem.body)
            else:
                self._write(" ")
                self._write_block(elem.body)

    def _write_extern_c_guard(self, elem: core.ExternCGuard) -> None:
        self._write_directive(core.IfdefDirective("__cplusplus"))
        self._eol()
        self._start_line()
        self._write('extern "C"')
        if self.style.brace_wrapping.after_extern_block:
            self._eol()
            self._start_line()
            self._write("{")
        else:
            self._write(" {")
        self._eol()
        self._start_line()
        self._write_directive(core.EndifDirective())
        self._eol()
        self._write_line("")
        if len(elem.body.elements) > 0:
            self._write_sequence(elem.body)
            self._write_line("")
        self._start_line()
        self._write_directive(core.IfdefDirective("__cplusplus"))
        self._eol()
        self._start_line()
        self._write("}")
        self._eol()
        self._start_line()
        self._write_directive(core.EndifDirective())
        self._write_line_comment(core.LineComment('extern "C"'))
        self._eol()
