"""
Factory classes
"""
from collections import namedtuple
from collections.abc import Mapping, Sequence as PySequence
from typing import Union, Any
from cfile import core

BuiltInTypes = namedtuple("BuiltInTypes", ["char",
                                           "short",
                                           "int",
                                           "long",
                                           "float",
                                           "double"])

types = BuiltInTypes(core.Type("char"),
                     core.Type("short"),
                     core.Type("int"),
                     core.Type("long"),
                     core.Type("float"),
                     core.Type("double")
                     )


class CFactory:  # pylint: disable=too-many-public-methods
    """
    Factory for creating C language elements and code sequences.
    """

    def blank(self) -> core.Blank:
        """
        Creates a blank line element.

        Returns:
            A new :class:`~cfile.core.Blank` instance.
        """
        return core.Blank()

    def line(self, inner: Any) -> core.Line:
        """
        Creates a single line of code without appending a trailing semicolon ``;``.

        Args:
            inner: A string, :class:`~cfile.core.Element`, or list of parts to write on the line.

        Returns:
            A new :class:`~cfile.core.Line` instance.
        """
        return core.Line(inner)

    def whitespace(self, width: int) -> core.Whitespace:
        """
        Creates horizontal whitespace of a given character width.

        Args:
            width: Number of space characters to emit.

        Returns:
            A new :class:`~cfile.core.Whitespace` instance.
        """
        return core.Whitespace(width)

    def line_comment(self,
                     text: str | PySequence[str],
                     padding: int = 1,
                     margin: int = 1,
                     absolute: bool = False) -> core.LineComment:
        """
        Creates a ``//`` comment.

        Args:
            text: Comment text as a single string (may be multi-line) or a sequence of line strings.
            padding: Number of spaces before ``//`` when placed after another element on the
                same line (or the number of characters from the start of the line before ``//``
                when ``absolute=True``).
            margin: Number of spaces between ``//`` and the comment text.
            absolute: When ``True``, ``padding`` is measured from the start of the line rather
                than from the end of the preceding element.

        Returns:
            A new :class:`~cfile.core.LineComment` instance.
        """
        return core.LineComment(text, padding=padding, margin=margin, absolute=absolute)

    def block_comment(self,
                      text: str | PySequence[str],
                      padding: int = 1,
                      margin: int = 1,
                      absolute: bool = False,
                      width: int = 0,
                      line_start: str = "") -> core.BlockComment:
        """
        Creates a block comment (``/* ... */``).

        Args:
            text: Comment text as a single string (may be multi-line) or a sequence of line strings.
            padding: Number of spaces before ``/*`` when placed after another element on the
                same line (or the number of characters from the start of the line before ``/*``
                when ``absolute=True``).
            margin: Number of spaces between ``/*`` / ``*/`` and the comment text when ``width == 0``.
            absolute: When ``True``, ``padding`` is measured from the start of the line rather
                than from the end of the preceding element.
            width: When ``> 0``, prints a banner of ``width`` asterisks on the opening and closing lines
                and places ``text`` on the lines in between (ignoring ``margin``).
            line_start: Prefix prepended to each inner line when ``width > 0`` (e.g. ``"* "``).

        Returns:
            A new :class:`~cfile.core.BlockComment` instance.
        """
        return core.BlockComment(
            text,
            padding=padding,
            margin=margin,
            absolute=absolute,
            width=width,
            line_start=line_start,
        )

    def sequence(self, elements: Any | PySequence[Any] | None = None) -> core.Sequence:
        """
        Creates an unbraced sequence of code elements.

        Args:
            elements: Optional initial element or list of elements to append to the sequence.

        Returns:
            A new :class:`~cfile.core.Sequence` instance.
        """
        return core.Sequence(elements)

    def directive(self, text: str) -> core.Directive:
        """
        Creates a custom preprocessor directive (``#<text>``).

        Args:
            text: Directive text following ``#``.

        Returns:
            A new :class:`~cfile.core.Directive` instance.
        """
        return core.Directive(text)

    def include_directive(self, path_to_file: str, sys: bool = False) -> core.IncludeDirective:
        """
        Creates an ``#include`` preprocessor directive.

        Args:
            path_to_file: Header file path to include.
            sys: When ``True``, wraps the path in angle brackets (``#include <...>``);
                when ``False`` (the default), wraps it in double quotes (``#include "..."``).

        Returns:
            A new :class:`~cfile.core.IncludeDirective` instance.
        """
        return core.IncludeDirective(path_to_file, sys=sys)

    def include_next_directive(self, path_to_file: str, sys: bool = False) -> core.IncludeNextDirective:
        """
        Creates an ``#include_next`` preprocessor directive (GCC/Clang extension).

        Args:
            path_to_file: Header file path to include.
            sys: When ``True``, wraps the path in angle brackets (``#include_next <...>``);
                when ``False`` (the default), wraps it in double quotes (``#include_next "..."``).

        Returns:
            A new :class:`~cfile.core.IncludeNextDirective` instance.
        """
        return core.IncludeNextDirective(path_to_file, sys=sys)

    def embed_directive(self,
                        path_to_file: str,
                        sys: bool = False,
                        params: str | PySequence[str] | None = None) -> core.EmbedDirective:
        """
        Creates a C23 ``#embed`` preprocessor directive.

        Args:
            path_to_file: Resource file path to embed.
            sys: When ``True``, wraps the path in angle brackets (``#embed <...>``);
                when ``False`` (the default), wraps it in double quotes (``#embed "..."``).
            params: Optional embed parameter string or sequence of parameter strings
                (e.g. ``"limit(256)"`` or ``["limit(256)", "if_empty(0)"]``).

        Returns:
            A new :class:`~cfile.core.EmbedDirective` instance.
        """
        return core.EmbedDirective(path_to_file, sys=sys, params=params)

    def define_directive(self,
                         left: str,
                         right: str | int | float | PySequence[str] | core.Element | None = None,
                         params: PySequence[str] | str | None = None) -> core.DefineDirective:
        """
        Creates a ``#define <left>[(params)] [right]`` preprocessor directive.

        Args:
            left: Macro name or function-like macro signature (e.g. ``"MAX(a, b)"``).
            right: Optional macro expansion value (single-line value, ``\\n``-delimited
                string, list of lines for multi-line ``\\`` continuations, or a
                :class:`~cfile.core.Element` such as :class:`~cfile.core.FunctionCall`
                or :class:`~cfile.core.DoWhileStatement`).
            params: Optional parameter name or list of parameter names for a function-like
                macro (rendered as ``left(p1, p2)`` with no space before ``(``).

        Returns:
            A new :class:`~cfile.core.DefineDirective` instance.
        """
        return core.DefineDirective(left, right, params=params)

    def undef_directive(self, identifier: str) -> core.UndefDirective:
        """
        Creates an ``#undef <identifier>`` preprocessor directive.

        Args:
            identifier: Preprocessor macro identifier to undefine.

        Returns:
            A new :class:`~cfile.core.UndefDirective` instance.
        """
        return core.UndefDirective(identifier)

    def if_directive(self, expression: str) -> core.IfDirective:
        """
        Creates an ``#if <expression>`` preprocessor directive.

        Args:
            expression: Constant preprocessor expression to evaluate.

        Returns:
            A new :class:`~cfile.core.IfDirective` instance.
        """
        return core.IfDirective(expression)

    def ifdef_directive(self, identifier: str) -> core.IfdefDirective:
        """
        Creates an ``#ifdef <identifier>`` preprocessor directive.

        Args:
            identifier: Preprocessor macro identifier to test.

        Returns:
            A new :class:`~cfile.core.IfdefDirective` instance.
        """
        return core.IfdefDirective(identifier)

    def ifndef_directive(self, identifier: str) -> core.IfndefDirective:
        """
        Creates an ``#ifndef <identifier>`` preprocessor directive.

        Args:
            identifier: Preprocessor macro identifier to test.

        Returns:
            A new :class:`~cfile.core.IfndefDirective` instance.
        """
        return core.IfndefDirective(identifier)

    def elif_directive(self, expression: str) -> core.ElifDirective:
        """
        Creates an ``#elif <expression>`` preprocessor directive.

        Args:
            expression: Constant preprocessor expression to evaluate.

        Returns:
            A new :class:`~cfile.core.ElifDirective` instance.
        """
        return core.ElifDirective(expression)

    def elifdef_directive(self, identifier: str) -> core.ElifdefDirective:
        """
        Creates a C23 ``#elifdef <identifier>`` preprocessor directive.

        Args:
            identifier: Preprocessor macro identifier to test.

        Returns:
            A new :class:`~cfile.core.ElifdefDirective` instance.
        """
        return core.ElifdefDirective(identifier)

    def elifndef_directive(self, identifier: str) -> core.ElifndefDirective:
        """
        Creates a C23 ``#elifndef <identifier>`` preprocessor directive.

        Args:
            identifier: Preprocessor macro identifier to test.

        Returns:
            A new :class:`~cfile.core.ElifndefDirective` instance.
        """
        return core.ElifndefDirective(identifier)

    def else_directive(self) -> core.ElseDirective:
        """
        Creates an ``#else`` preprocessor directive.

        Returns:
            A new :class:`~cfile.core.ElseDirective` instance.
        """
        return core.ElseDirective()

    def endif_directive(self) -> core.EndifDirective:
        """
        Creates an ``#endif`` preprocessor directive.

        Returns:
            A new :class:`~cfile.core.EndifDirective` instance.
        """
        return core.EndifDirective()

    def line_directive(self, line_number: int | str, filename: str | None = None) -> core.LineDirective:
        """
        Creates a ``#line <line_number> ["<filename>"]`` preprocessor directive.

        Args:
            line_number: Line number to set.
            filename: Optional source filename string.

        Returns:
            A new :class:`~cfile.core.LineDirective` instance.
        """
        return core.LineDirective(line_number, filename)

    def error_directive(self, message: str = "") -> core.ErrorDirective:
        """
        Creates an ``#error [message]`` preprocessor directive.

        Args:
            message: Diagnostic error message text.

        Returns:
            A new :class:`~cfile.core.ErrorDirective` instance.
        """
        return core.ErrorDirective(message)

    def warning_directive(self, message: str = "") -> core.WarningDirective:
        """
        Creates a ``#warning [message]`` preprocessor directive (C23 and compiler extension).

        Args:
            message: Diagnostic warning message text.

        Returns:
            A new :class:`~cfile.core.WarningDirective` instance.
        """
        return core.WarningDirective(message)

    def pragma_directive(self, tokens: str = "") -> core.PragmaDirective:
        """
        Creates a ``#pragma [tokens]`` preprocessor directive.

        Args:
            tokens: Pragma tokens following ``#pragma`` (e.g. ``"once"``).

        Returns:
            A new :class:`~cfile.core.PragmaDirective` instance.
        """
        return core.PragmaDirective(tokens)

    def extern(self, language: str, body: core.Sequence | None = None) -> core.Extern:
        """
        Creates an ``extern "<language>"`` linkage specification (e.g. ``extern "C"``
        or ``extern "C" { ... }``).

        Args:
            language: Language linkage string (such as ``"C"``).
            body: Optional :class:`~cfile.core.Sequence` of elements inside an
                ``extern "<language>" { ... }`` block.

        Returns:
            A new :class:`~cfile.core.Extern` instance.
        """
        return core.Extern(language, body)

    def extern_c_guard(self, body: core.Sequence | PySequence[Any] | None = None) -> core.ExternCGuard:
        """
        Wraps a header body in C/C++-compatible ``#ifdef __cplusplus`` / ``extern "C"`` guards.

        Returns an :class:`~cfile.core.ExternCGuard` element so it can be nested directly
        inside a :class:`~cfile.core.Sequence` or :meth:`header_guard` without emitting
        compound-statement braces, and respects :attr:`~cfile.style.BraceWrapping.after_extern_block`.

        Args:
            body: Optional :class:`~cfile.core.Sequence` or sequence of elements to place
                between the opening and closing ``extern "C"`` guards.

        Returns:
            A new :class:`~cfile.core.ExternCGuard` instance.
        """
        return core.ExternCGuard(body)

    def header_guard(self,
                     guard: str,
                     body: core.Sequence | PySequence[Any] | None = None,
                     extern_c: bool = False,
                     includes: core.Sequence | PySequence[Any] | None = None) -> core.Sequence:
        """
        Creates a header include guard (``#ifndef <guard>`` / ``#define <guard>`` ... ``#endif``).

        Args:
            guard: Include guard macro identifier (e.g. ``"MY_HEADER_H"``).
            body: Optional :class:`~cfile.core.Sequence` or sequence of elements inside the header.
            extern_c: When ``True``, wraps ``body`` in ``#ifdef __cplusplus`` / ``extern "C"`` guards.
            includes: Optional :class:`~cfile.core.Sequence` or sequence of include directives
                placed after the include guard and before any ``extern "C"`` block.

        Returns:
            A :class:`~cfile.core.Sequence` containing the complete guarded header.
        """
        seq = core.Sequence([
            core.IfndefDirective(guard),
            core.DefineDirective(guard),
        ])
        if includes is not None:
            inc_items = includes.elements if isinstance(includes, core.Sequence) else (
                list(includes) if isinstance(includes, PySequence) and not isinstance(includes, str) else [includes]
            )
            if len(inc_items) > 0:
                seq.append(core.Blank())
                for inc in inc_items:
                    seq.append(inc)
        if extern_c:
            seq.append(core.Blank())
            seq.append(self.extern_c_guard(body))
        elif body is not None:
            body_items = body.elements if isinstance(body, core.Sequence) else (
                list(body) if isinstance(body, PySequence) and not isinstance(body, str) else [body]
            )
            if len(body_items) > 0:
                seq.append(core.Blank())
                for elem in body_items:
                    seq.append(elem)
        seq.append(core.Blank())
        seq.append([core.EndifDirective(), core.LineComment(guard)])
        return seq

    def function(
        self,
        name: str,
        return_type: str | core.DataType | None = None,
        *,
        static: bool = False,
        const: bool = False,  # This is not const of the return type
        extern: bool = False,
        params: core.Variable | core.FunctionPointer | PySequence[core.Variable | core.FunctionPointer] | None = None,
        inline: bool = False,
        variadic: bool = False,
        attributes: core.AttributeInput = None,
    ) -> core.Function:
        """
        Creates a function entity.

        Wrap the returned object in :meth:`declaration` to emit its prototype or header,
        or pass it to :meth:`fn_call` to invoke it.

        Args:
            name: Function identifier name.
            return_type: Return data type name or :class:`~cfile.core.DataType`
                (defaults to ``"void"`` when ``None``).
            static: When ``True``, adds the ``static`` storage class specifier.
            const: When ``True``, marks the function ``const`` (C++).
            extern: When ``True``, adds the ``extern`` storage class specifier.
            params: Optional single :class:`~cfile.core.Variable` / :class:`~cfile.core.FunctionPointer`
                or sequence of parameters.
            inline: When ``True``, adds the C99 ``inline`` function specifier.
            variadic: When ``True``, appends ``...`` to the parameter list.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Function` instance.
        """
        return core.Function(
            name,
            return_type,
            static=static,
            const=const,
            extern=extern,
            params=params,
            inline=inline,
            variadic=variadic,
            attributes=attributes,
        )

    def function_pointer(
        self,
        name: str | None = None,
        return_type: str | core.DataType | None = None,
        *,
        params: core.Variable | core.FunctionPointer | PySequence[core.Variable | core.FunctionPointer] | None = None,
        const: bool = False,
        volatile: bool = False,
        array: core.ArraySpec = None,
        variadic: bool = False,
    ) -> core.FunctionPointer:
        """
        Creates a C function pointer type or named declarator (e.g. ``void (*handler)(void* ctx)``).

        Args:
            name: Optional identifier name (may be ``None`` when used as an anonymous type
                inside :meth:`typedef`, :meth:`variable`, :meth:`struct_member`, or :meth:`union_member`).
            return_type: Return data type name or :class:`~cfile.core.DataType`
                (defaults to ``"void"`` when ``None``).
            params: Optional single parameter or list of parameters.
            const: When ``True``, qualifies the function pointer itself as ``(* const ...)``.
            volatile: When ``True``, qualifies the function pointer itself as ``(* volatile ...)``.
            array: Optional array dimension specification (e.g. ``void (*handlers[4])(void)``).
            variadic: When ``True``, appends ``...`` to the parameter list.

        Returns:
            A new :class:`~cfile.core.FunctionPointer` instance.
        """
        return core.FunctionPointer(
            name,
            return_type,
            params=params,
            const=const,
            volatile=volatile,
            array=array,
            variadic=variadic,
        )

    def type(self,
             type_ref: str | core.DataType,
             *,
             const: bool = False,
             pointer: bool | int = False,
             volatile: bool = False,
             array: core.ArraySpec = None,
             restrict: bool = False,
             atomic: bool = False) -> core.Type:
        """
        Creates a C data type reference.

        Args:
            type_ref: Base type name (e.g. ``"int"``, ``"char"``) or :class:`~cfile.core.DataType`
                (such as :class:`~cfile.core.Type`, :class:`~cfile.core.TypeDef`,
                :class:`~cfile.core.Struct`, :class:`~cfile.core.Union`, or :class:`~cfile.core.Enum`).
            const: When ``True``, qualifies the type with ``const``.
            pointer: When ``True`` or an integer ``>= 1``, makes the type a pointer (``*`` or ``**``).
            volatile: When ``True``, qualifies the type with ``volatile``.
            array: Optional array dimension specification.
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, qualifies the type with C11 ``_Atomic``.

        Returns:
            A new :class:`~cfile.core.Type` instance.
        """
        return core.Type(
            type_ref,
            const=const,
            pointer=pointer,
            volatile=volatile,
            array=array,
            restrict=restrict,
            atomic=atomic,
        )

    def struct_member(self,
                      name: str,
                      data_type: str | core.DataType | core.Declaration,
                      *,
                      const: bool = False,
                      pointer: bool | int = False,
                      array: core.ArraySpec = None,
                      volatile: bool = False,
                      bit_width: int | None = None,
                      comment: core.CommentInput = None,
                      restrict: bool = False,
                      atomic: bool = False,
                      attributes: core.AttributeInput = None) -> core.StructMember:
        """
        Creates a struct member field.

        Args:
            name: Field identifier name.
            data_type: Field data type name, :class:`~cfile.core.DataType`, or nested struct/union
                :class:`~cfile.core.Declaration`.
            const: When ``True``, qualifies the pointer (``* const``) if ``pointer`` is set,
                or qualifies the value type (``const T``) when ``not pointer``.
            pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer.
            array: Optional array dimension specification (``int``, ``str``, or list/tuple of dimensions).
            volatile: When ``True``, qualifies the pointer (``* volatile``) if ``pointer`` is set,
                or qualifies the value type (``volatile T``) when ``not pointer``.
            bit_width: Optional bit-field width (emits ``name : <bit_width>``).
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`~cfile.core.Comment`).
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.StructMember` instance.
        """
        return core.StructMember(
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

    def struct(
        self,
        name: str | None = None,
        members: (
            core.StructMember | core.FunctionPointer | core.StaticAssert
            | PySequence[core.StructMember | core.FunctionPointer | core.StaticAssert] | None
        ) = None,
        *,
        attributes: core.AttributeInput = None,
    ) -> core.Struct:
        """
        Creates a C ``struct`` type entity.

        When used directly in a statement, emits a forward declaration or type reference
        (``struct <name>``). When wrapped in :meth:`declaration`, emits the full struct
        definition with its members.

        Args:
            name: Optional struct tag name (``None`` for an anonymous ``struct``).
            members: Optional single :class:`~cfile.core.StructMember` / :class:`~cfile.core.FunctionPointer`
                or list of members.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Struct` instance.
        """
        return core.Struct(name, members, attributes=attributes)

    def union_member(self,
                     name: str,
                     data_type: str | core.DataType | core.Declaration,
                     *,
                     const: bool = False,
                     pointer: bool | int = False,
                     array: core.ArraySpec = None,
                     volatile: bool = False,
                     bit_width: int | None = None,
                     comment: core.CommentInput = None,
                     restrict: bool = False,
                     atomic: bool = False,
                     attributes: core.AttributeInput = None) -> core.UnionMember:
        """
        Creates a union member field.

        Args:
            name: Field identifier name.
            data_type: Field data type name, :class:`~cfile.core.DataType`, or nested struct/union
                :class:`~cfile.core.Declaration`.
            const: When ``True``, qualifies the pointer (``* const``) if ``pointer`` is set,
                or qualifies the value type (``const T``) when ``not pointer``.
            pointer: When ``True`` or an integer ``>= 1``, declares the field as a pointer.
            array: Optional array dimension specification (``int``, ``str``, or list/tuple of dimensions).
            volatile: When ``True``, qualifies the pointer (``* volatile``) if ``pointer`` is set,
                or qualifies the value type (``volatile T``) when ``not pointer``.
            bit_width: Optional bit-field width (emits ``name : <bit_width>``).
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`~cfile.core.Comment`).
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.UnionMember` instance.
        """
        return core.UnionMember(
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

    def union(
        self,
        name: str | None = None,
        members: (
            core.StructMember | core.FunctionPointer | core.StaticAssert
            | PySequence[core.StructMember | core.FunctionPointer | core.StaticAssert] | None
        ) = None,
        *,
        attributes: core.AttributeInput = None,
    ) -> core.Union:
        """
        Creates a C ``union`` type entity.

        When used directly in a statement, emits a forward declaration or type reference
        (``union <name>``). When wrapped in :meth:`declaration`, emits the full union
        definition with its members.

        Args:
            name: Optional union tag name (``None`` for an anonymous ``union``).
            members: Optional single :class:`~cfile.core.UnionMember` / :class:`~cfile.core.StructMember`
                / :class:`~cfile.core.FunctionPointer` or list of members.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Union` instance.
        """
        return core.Union(name, members, attributes=attributes)

    def enum_member(self,
                    name: str,
                    value: int | str | core.Element | None = None,
                    prefix: str = "",
                    comment: core.CommentInput = None) -> core.EnumMember:
        """
        Creates an ``enum`` member constant.

        Args:
            name: Enumerator identifier name (without ``prefix``).
            value: Optional explicit integer, string expression, or :class:`~cfile.core.Element` value.
            prefix: Optional prefix prepended to ``name`` when rendered.
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`~cfile.core.Comment`).

        Returns:
            A new :class:`~cfile.core.EnumMember` instance.
        """
        return core.EnumMember(name, value, prefix, comment=comment)

    def enum(self,
             name: str | None = None,
             members: (
                 core.EnumMemberInput
                 | PySequence[core.EnumMemberInput]
                 | Mapping[str, int | str | core.Element | None]
                 | None
             ) = None,
             *,
             prefix: str = "",
             attributes: core.AttributeInput = None) -> core.Enum:
        """
        Creates a C ``enum`` type entity.

        When used directly in a statement or variable type, emits ``enum <name>``.
        When wrapped in :meth:`declaration`, emits the full ``enum`` definition with
        its enumerator list.

        Args:
            name: Optional enum tag name (``None`` for an anonymous ``enum``).
            members: Optional initial enumerator(s). Accepts a single
                :class:`~cfile.core.EnumMember`, ``str``, or ``(name, value)`` tuple;
                a list of any of those; or a ``dict`` mapping enumerator names to values.
            prefix: Optional prefix string automatically prepended to every member's
                name when declared or referenced.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Enum` instance.
        """
        return core.Enum(name, members, prefix=prefix, attributes=attributes)

    def variable(self,
                 name: str,
                 data_type: str | core.DataType | core.Declaration,
                 *,
                 const: bool = False,
                 pointer: bool | int = False,
                 extern: bool = False,
                 static: bool = False,
                 array: core.ArraySpec = None,
                 volatile: bool = False,
                 restrict: bool = False,
                 atomic: bool = False,
                 register: bool = False,
                 thread_local: bool = False,
                 attributes: core.AttributeInput = None) -> core.Variable:
        """
        Creates a C variable entity.

        Wrap the returned object in :meth:`declaration` to declare the variable, or pass it
        directly to expressions, statements, function calls, or Python f-strings to emit
        its identifier name.

        Args:
            name: Variable identifier name.
            data_type: Variable type name, :class:`~cfile.core.DataType` (including
                :class:`~cfile.core.Type`, :class:`~cfile.core.Struct`, :class:`~cfile.core.Union`,
                :class:`~cfile.core.Enum`, :class:`~cfile.core.FunctionPointer`, or
                :class:`~cfile.core.TypeDef`), or inline struct/union :class:`~cfile.core.Declaration`.
            const: When ``True``, qualifies the pointer (``* const``) if ``pointer`` is set,
                or qualifies the value type (``const T``) when ``not pointer``.
            pointer: When ``True`` or an integer ``>= 1``, declares the variable as a pointer
                (or multi-level pointer) to ``data_type``.
            extern: When ``True``, adds the ``extern`` storage class specifier.
            static: When ``True``, adds the ``static`` storage class specifier.
            array: Optional array dimension specification (``int``, ``str``, or list/tuple of dimensions).
            volatile: When ``True``, qualifies the pointer (``* volatile``) if ``pointer`` is set,
                or qualifies the value type (``volatile T``) when ``not pointer``.
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            register: When ``True``, adds the ``register`` storage class specifier.
            thread_local: When ``True``, adds ``_Thread_local`` (before C23) or ``thread_local``
                (in C23 and later).
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Variable` instance.
        """
        return core.Variable(
            name,
            data_type,
            const=const,
            pointer=pointer,
            extern=extern,
            static=static,
            array=array,
            volatile=volatile,
            restrict=restrict,
            atomic=atomic,
            register=register,
            thread_local=thread_local,
            attributes=attributes,
        )

    def typedef(self,
                name: str,
                base_type: str | core.DataType | core.Declaration,
                *,
                const: bool = False,
                pointer: bool | int = False,
                volatile: bool = False,
                array: core.ArraySpec = None,
                restrict: bool = False,
                atomic: bool = False,
                attributes: core.AttributeInput = None) -> core.TypeDef:
        """
        Creates a ``typedef`` type alias entity.

        Wrap the returned object in :meth:`declaration` to emit the ``typedef`` declaration,
        or pass the object as the ``data_type`` of a :meth:`variable` to reference the alias name.

        Args:
            name: New typedef alias name.
            base_type: Target type name, :class:`~cfile.core.DataType`, or inline struct
                :class:`~cfile.core.Declaration`.
            const: When ``True``, adds the ``const`` qualifier (on the pointer if ``pointer``
                is set, or on the base type otherwise).
            pointer: When ``True`` or an integer ``>= 1``, makes the typedef a pointer to ``base_type``.
            volatile: When ``True``, adds the ``volatile`` qualifier (on the pointer if ``pointer``
                is set, or on the base type otherwise).
            array: Optional array dimension specification.
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.TypeDef` instance.
        """
        return core.TypeDef(
            name,
            base_type,
            const=const,
            pointer=pointer,
            volatile=volatile,
            array=array,
            restrict=restrict,
            atomic=atomic,
            attributes=attributes,
        )

    def typedef_statement(self,
                          name: str,
                          base_type: str | core.DataType | core.Declaration,
                          *,
                          const: bool = False,
                          pointer: bool | int = False,
                          volatile: bool = False,
                          array: core.ArraySpec = None,
                          restrict: bool = False,
                          atomic: bool = False,
                          attributes: core.AttributeInput = None) -> core.Statement:
        """
        Creates a semicolon-terminated ``typedef`` declaration statement (shorthand for
        ``C.statement(C.declaration(C.typedef(...)))``).

        Anonymous :class:`~cfile.core.Struct`, :class:`~cfile.core.Union`, and
        :class:`~cfile.core.Enum` objects (``name=None``) passed as ``base_type`` are
        automatically wrapped in :class:`~cfile.core.Declaration`. Named aggregate types
        still require an explicit ``C.declaration(...)`` for an inline definition (and emit
        a tag reference like ``typedef struct foo foo_t;`` otherwise).

        Args:
            name: New typedef alias name.
            base_type: Target type name, :class:`~cfile.core.DataType`, or inline
                :class:`~cfile.core.Declaration`.
            const: When ``True``, adds the ``const`` qualifier.
            pointer: When ``True`` or an integer ``>= 1``, makes the typedef a pointer.
            volatile: When ``True``, adds the ``volatile`` qualifier.
            array: Optional array dimension specification.
            restrict: When ``True``, adds the C99 ``restrict`` qualifier (pointer types only).
            atomic: When ``True``, adds the C11 ``_Atomic`` qualifier.
            attributes: Optional :class:`~cfile.core.Attribute` or sequence of attributes.

        Returns:
            A new :class:`~cfile.core.Statement` wrapping a :class:`~cfile.core.Declaration`
            of a :class:`~cfile.core.TypeDef`.
        """
        return core.Statement(
            core.Declaration(
                core.TypeDef(
                    name,
                    base_type,
                    const=const,
                    pointer=pointer,
                    volatile=volatile,
                    array=array,
                    restrict=restrict,
                    atomic=atomic,
                    attributes=attributes,
                )
            )
        )

    def statement(self, expression: Any) -> core.Statement:
        """
        Wraps an expression or declaration in a semicolon-terminated C statement.

        Args:
            expression: Expression, :class:`~cfile.core.Element`, string, or tuple/list of parts.

        Returns:
            A new :class:`~cfile.core.Statement` instance.
        """
        return core.Statement(expression)

    def multi_statement(self, *expressions: Any) -> core.Statement:
        """
        Creates a semicolon-terminated statement containing multiple comma-separated
        expressions (e.g. ``i = 2, j = 3;``).

        When passed to the ``init`` or ``update`` clause of :meth:`for_statement` /
        :meth:`for_loop`, the trailing semicolon is omitted automatically.

        Args:
            *expressions: Two or more expressions (or :class:`~cfile.core.Element` objects)
                to chain with commas.

        Returns:
            A new :class:`~cfile.core.Statement` instance.
        """
        if len(expressions) == 0:
            raise ValueError("multi_statement requires at least one expression")
        return core.Statement(list(expressions))

    def assignment(self, lhs: Any, rhs: Any) -> core.Assignment:
        """
        Creates an assignment expression (``<lhs> = <rhs>``).

        Args:
            lhs: Left-hand side variable or expression.
            rhs: Right-hand side value or expression.

        Returns:
            A new :class:`~cfile.core.Assignment` instance.
        """
        return core.Assignment(lhs, rhs)

    def str_literal(
        self,
        text: str | PySequence[str],
        *,
        escape: bool = False,
        multiline: bool = False,
    ) -> core.StringLiteral:
        """
        Creates a double-quoted C string literal (single-line or multi-line concatenated).

        Args:
            text: String content, or a sequence of string chunks for adjacent C string literals.
            escape: When ``True``, escapes special C characters (``\\``, ``"``, ``\\n``, ``\\r``,
                ``\\t``, ``\\0``, and control bytes). Defaults to ``False``.
            multiline: When ``True``, splits multi-line text (or sequence chunks) across indented
                lines as adjacent C string literals. Defaults to ``False``.

        Returns:
            A new :class:`~cfile.core.StringLiteral` instance.
        """
        return core.StringLiteral(text, escape=escape, multiline=multiline)

    def init_entry(
        self,
        value: Any,
        *,
        designator: str | int | None = None,
        comment: core.CommentInput = None,
    ) -> core.InitializerEntry:
        """
        Creates a single entry inside an :class:`~cfile.core.Initializer` with an optional
        C99 designator and trailing comment.

        Args:
            value: Entry initializer value.
            designator: Optional struct field name (``"field"`` or ``".field"``) or integer
                array index (``0`` -> ``"[0]"``).
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`~cfile.core.Comment`).

        Returns:
            A new :class:`~cfile.core.InitializerEntry` instance.
        """
        return core.InitializerEntry(value, designator=designator, comment=comment)

    def init_row(
        self,
        values: PySequence[Any],
        *,
        comment: core.CommentInput = None,
    ) -> core.InitializerRow:
        """
        Creates a flat row of multiple array initializer values emitted on a single line
        without nested braces, optionally followed by a trailing comment.

        Args:
            values: Non-empty sequence of flat initializer values for one row.
            comment: Optional trailing comment (``str`` for ``// ...`` or :class:`~cfile.core.Comment`).

        Returns:
            A new :class:`~cfile.core.InitializerRow` instance.
        """
        return core.InitializerRow(values, comment=comment)

    def initializer(
        self,
        items: PySequence[Any] | Mapping[str | int, Any] | None = None,
        *,
        multiline: bool = True,
        items_per_line: int | None = None,
        trailing_comma: bool = True,
        space_around_equals: bool = True,
    ) -> core.Initializer:
        """
        Creates a formatted C brace-enclosed array or struct initializer (``{ ... }``).

        Args:
            items: Optional sequence of values / :class:`~cfile.core.InitializerEntry` /
                :class:`~cfile.core.InitializerRow` objects, or a mapping of ``field_name -> value``.
            multiline: When ``True`` (the default), formats non-empty entries across indented lines.
            items_per_line: Optional positive integer chunk size for wrapping flat array values
                into rows of up to ``items_per_line`` elements per line.
            trailing_comma: When ``True`` (the default), appends a trailing comma after the final
                entry in multi-line mode.
            space_around_equals: When ``True`` (the default), emits spaces around ``=`` in
                designated entries (``.field = value``).

        Returns:
            A new :class:`~cfile.core.Initializer` instance.
        """
        return core.Initializer(
            items,
            multiline=multiline,
            items_per_line=items_per_line,
            trailing_comma=trailing_comma,
            space_around_equals=space_around_equals,
        )

    def array_initializer(
        self,
        items: PySequence[Any] | None = None,
        *,
        multiline: bool = True,
        items_per_line: int | None = None,
        trailing_comma: bool = True,
    ) -> core.Initializer:
        """
        Creates a formatted C array initializer (shorthand for :meth:`initializer`).

        Args:
            items: Optional sequence of array elements, :class:`~cfile.core.InitializerEntry`,
                or :class:`~cfile.core.InitializerRow` objects.
            multiline: When ``True`` (the default), formats non-empty entries across indented lines.
            items_per_line: Optional positive integer chunk size for wrapping flat array elements
                into rows of up to ``items_per_line`` values per line.
            trailing_comma: When ``True`` (the default), appends a trailing comma after the final
                entry in multi-line mode.

        Returns:
            A new :class:`~cfile.core.Initializer` instance.
        """
        return core.Initializer(
            items,
            multiline=multiline,
            items_per_line=items_per_line,
            trailing_comma=trailing_comma,
        )

    def struct_initializer(
        self,
        fields: PySequence[Any] | Mapping[str | int, Any] | None = None,
        *,
        multiline: bool = True,
        trailing_comma: bool = True,
        space_around_equals: bool = True,
    ) -> core.Initializer:
        """
        Creates a formatted C struct or union initializer (shorthand for :meth:`initializer`).

        Args:
            fields: Optional mapping of ``field_name -> value`` (for C99 designated initializers)
                or sequence of positional / :class:`~cfile.core.InitializerEntry` items.
            multiline: When ``True`` (the default), formats non-empty fields across indented lines.
            trailing_comma: When ``True`` (the default), appends a trailing comma after the final
                field in multi-line mode.
            space_around_equals: When ``True`` (the default), emits spaces around ``=`` in
                designated fields (``.field = value``).

        Returns:
            A new :class:`~cfile.core.Initializer` instance.
        """
        return core.Initializer(
            fields,
            multiline=multiline,
            trailing_comma=trailing_comma,
            space_around_equals=space_around_equals,
        )

    arg_types = int | float | str | core.Element

    def fn_call(self,
                name: str | core.Function,
                args: PySequence[arg_types] | arg_types | None = None) -> core.FunctionCall:
        """
        Creates a function call expression (``<name>(<args>)``).

        Args:
            name: Function name as a ``str``, or a :class:`~cfile.core.Function` object.
                When a :class:`~cfile.core.Function` is provided, the number of supplied
                arguments is validated against ``len(name.params)``.
            args: Optional single argument or sequence of arguments.

        Returns:
            A new :class:`~cfile.core.FunctionCall` instance.
        """
        if args is None:
            return core.FunctionCall(name, None)
        elif isinstance(args, PySequence) and not isinstance(args, str):
            return core.FunctionCall(name, args)
        else:
            return core.FunctionCall(name, [args])

    def func_call(self,
                  name: str | core.Function,
                  args: PySequence[arg_types] | arg_types | None = None) -> core.FunctionCall:
        """
        Alias for :meth:`fn_call`.

        Args:
            name: Function name as a ``str``, or a :class:`~cfile.core.Function` object.
            args: Optional single argument or list of arguments.

        Returns:
            A new :class:`~cfile.core.FunctionCall` instance.
        """
        return self.fn_call(name, args)

    def fn_return(self, expression: int | float | bool | str | core.Element | None = None) -> core.FunctionReturn:
        """
        Creates a ``return`` expression (to be wrapped in :meth:`statement`).

        Args:
            expression: Optional return value or expression. When ``None``, emits a
                void ``return``.

        Returns:
            A new :class:`~cfile.core.FunctionReturn` instance.
        """
        return core.FunctionReturn(expression)

    def func_return(self, expression: int | float | bool | str | core.Element | None = None) -> core.FunctionReturn:
        """
        Alias for :meth:`fn_return`.

        Args:
            expression: Optional return value or expression.

        Returns:
            A new :class:`~cfile.core.FunctionReturn` instance.
        """
        return self.fn_return(expression)

    def return_statement(self,
                         expression: int | float | bool | str | core.Element | None = None) -> core.ReturnStatement:
        """
        Creates a complete semicolon-terminated ``return`` statement.

        Args:
            expression: Optional return value or expression. When ``None``, emits ``return;``.

        Returns:
            A new :class:`~cfile.core.ReturnStatement` instance.
        """
        return core.ReturnStatement(expression)

    def declaration(self,
                    element: core.Variable | core.Function | core.DataType,
                    content: Any | None = None) -> core.Declaration:
        """
        Wraps a variable, function, struct, union, enum, or typedef to emit its full C declaration.

        Args:
            element: The :class:`~cfile.core.Variable`, :class:`~cfile.core.Function`, or
                :class:`~cfile.core.DataType` to declare.
            content: Optional initial value (when ``element`` is a :class:`~cfile.core.Variable`)
                or function body :class:`~cfile.core.Sequence` (when ``element`` is a
                :class:`~cfile.core.Function`).

        Returns:
            A new :class:`~cfile.core.Declaration` instance.
        """
        return core.Declaration(element, content)

    def declaration_statement(self,
                              element: core.Variable | core.Function | core.DataType,
                              content: Any | None = None) -> core.Statement:
        """
        Creates a semicolon-terminated declaration statement (shorthand for
        ``C.statement(C.declaration(element, content))``).

        Args:
            element: The :class:`~cfile.core.Variable`, :class:`~cfile.core.Function`, or
                :class:`~cfile.core.DataType` to declare.
            content: Optional initial value when ``element`` is a :class:`~cfile.core.Variable`.

        Returns:
            A new :class:`~cfile.core.Statement` wrapping a :class:`~cfile.core.Declaration`.
        """
        return core.Statement(core.Declaration(element, content))

    def multi_declaration(
        self,
        *items: core.Variable | core.Declaration | tuple[core.Variable, Any],
    ) -> core.MultiDeclaration:
        """
        Creates a multi-variable declaration sharing a common base type
        (e.g. ``int i = 0, j = 0, *k = NULL``).

        All variables must share the same base data type and storage class.

        Args:
            *items: Variables to declare. Each item may be a :class:`~cfile.core.Variable`,
                a ``(Variable, init_value)`` 2-tuple, or a :class:`~cfile.core.Declaration`
                wrapping a :class:`~cfile.core.Variable`.

        Returns:
            A new :class:`~cfile.core.MultiDeclaration` instance.
        """
        return core.MultiDeclaration(*items)

    def multi_declaration_statement(
        self,
        *items: core.Variable | core.Declaration | tuple[core.Variable, Any],
    ) -> core.Statement:
        """
        Creates a semicolon-terminated multi-variable declaration statement (shorthand for
        ``C.statement(C.multi_declaration(*items))``).

        Args:
            *items: Variables to declare. Each item may be a :class:`~cfile.core.Variable`,
                a ``(Variable, init_value)`` 2-tuple, or a :class:`~cfile.core.Declaration`
                wrapping a :class:`~cfile.core.Variable`.

        Returns:
            A new :class:`~cfile.core.Statement` wrapping a :class:`~cfile.core.MultiDeclaration`.
        """
        return core.Statement(core.MultiDeclaration(*items))

    def if_statement(self,
                     condition: Any | None = None,
                     branch: Union[core.Statement, core.Sequence, None] = None) -> core.IfStatement:
        """
        Creates an ``if / else if / else`` statement.

        Additional branches can be chained using :meth:`~cfile.core.IfStatement.else_if`,
        :meth:`~cfile.core.IfStatement.else_branch`, or :meth:`~cfile.core.IfStatement.append`.

        Args:
            condition: Optional initial ``if`` condition expression (or :class:`~cfile.core.Sequence`
                of condition parts).
            branch: Optional initial ``if`` branch (:class:`~cfile.core.Statement` for an unbraced
                single-line branch, or :class:`~cfile.core.Sequence` for a brace-enclosed block).

        Returns:
            A new :class:`~cfile.core.IfStatement` instance.
        """
        return core.IfStatement(condition, branch)

    def break_statement(self) -> core.BreakStatement:
        """
        Creates a ``break;`` statement.

        Returns:
            A new :class:`~cfile.core.BreakStatement` instance.
        """
        return core.BreakStatement()

    def continue_statement(self) -> core.ContinueStatement:
        """
        Creates a ``continue;`` statement.

        Returns:
            A new :class:`~cfile.core.ContinueStatement` instance.
        """
        return core.ContinueStatement()

    def named_label(self, name: str) -> core.NamedLabel:
        """
        Creates a named target label (``<name>:``) for ``goto`` statements.

        Args:
            name: Label identifier name.

        Returns:
            A new :class:`~cfile.core.NamedLabel` instance.
        """
        return core.NamedLabel(name)

    def goto_statement(self, label: str | core.NamedLabel) -> core.GotoStatement:
        """
        Creates a ``goto <label>;`` statement.

        Args:
            label: Target label name as a ``str`` or a :class:`~cfile.core.NamedLabel` instance.

        Returns:
            A new :class:`~cfile.core.GotoStatement` instance.
        """
        return core.GotoStatement(label)

    def switch_label(self, value: int | str | core.Element) -> core.SwitchLabel:
        """
        Creates a ``case <value>:`` label for use inside a ``switch`` body.

        Args:
            value: Case constant (integer, string identifier, or :class:`~cfile.core.Element`).

        Returns:
            A new :class:`~cfile.core.SwitchLabel` instance.
        """
        return core.SwitchLabel(value)

    def switch_default(self) -> core.SwitchDefault:
        """
        Creates a ``default:`` label for use inside a ``switch`` body.

        Returns:
            A new :class:`~cfile.core.SwitchDefault` instance.
        """
        return core.SwitchDefault()

    def switch(self,
               expression: Any,
               body: Union[core.Statement, core.Sequence, None] = None) -> core.SwitchStatement:
        """
        Creates a ``switch (<expression>)`` statement.

        Args:
            expression: Controlling expression evaluated by the ``switch``.
            body: Body of the ``switch`` (typically a :class:`~cfile.core.Sequence` containing
                :class:`~cfile.core.SwitchLabel`, :class:`~cfile.core.SwitchDefault`, and statements).

        Returns:
            A new :class:`~cfile.core.SwitchStatement` instance.
        """
        return core.SwitchStatement(expression, body)

    def switch_statement(self,
                         expression: Any,
                         body: Union[core.Statement, core.Sequence, None] = None) -> core.SwitchStatement:
        """
        Alias for :meth:`switch`.

        Args:
            expression: Controlling expression evaluated by the ``switch``.
            body: Body of the ``switch``.

        Returns:
            A new :class:`~cfile.core.SwitchStatement` instance.
        """
        return core.SwitchStatement(expression, body)

    def while_statement(self,
                        condition: Any,
                        body: Union[core.Statement, core.Sequence, None] = None) -> core.WhileStatement:
        """
        Creates a ``while (<condition>)`` loop statement.

        Args:
            condition: Loop continuation condition expression (or :class:`~cfile.core.Sequence`
                of condition parts).
            body: Loop body (:class:`~cfile.core.Statement` for an unbraced single-line body,
                :class:`~cfile.core.Sequence` for a braced block, or ``None`` for an empty block).

        Returns:
            A new :class:`~cfile.core.WhileStatement` instance.
        """
        return core.WhileStatement(condition, body)

    def while_loop(self,
                   condition: Any,
                   body: Union[core.Statement, core.Sequence, None] = None) -> core.WhileStatement:
        """
        Alias for :meth:`while_statement`.

        Args:
            condition: Loop continuation condition expression.
            body: Loop body.

        Returns:
            A new :class:`~cfile.core.WhileStatement` instance.
        """
        return core.WhileStatement(condition, body)

    def do_while_statement(self,
                           body: Union[core.Statement, core.Sequence, None],
                           condition: Any) -> core.DoWhileStatement:
        """
        Creates a ``do ... while (<condition>);`` loop statement.

        Args:
            body: Loop body (:class:`~cfile.core.Statement` for an unbraced single-line body,
                :class:`~cfile.core.Sequence` for a braced block, or ``None`` for an empty block).
            condition: Loop continuation condition expression.

        Returns:
            A new :class:`~cfile.core.DoWhileStatement` instance.
        """
        return core.DoWhileStatement(body, condition)

    def do_while(self,
                 body: Union[core.Statement, core.Sequence, None],
                 condition: Any) -> core.DoWhileStatement:
        """
        Alias for :meth:`do_while_statement`.

        Args:
            body: Loop body.
            condition: Loop continuation condition expression.

        Returns:
            A new :class:`~cfile.core.DoWhileStatement` instance.
        """
        return core.DoWhileStatement(body, condition)

    def for_statement(self,
                      init: Any | None = None,
                      condition: Any | None = None,
                      update: Any | None = None,
                      body: Union[core.Statement, core.Sequence, None] = None) -> core.ForStatement:
        """
        Creates a ``for (<init>; <condition>; <update>)`` loop statement.

        Args:
            init: Optional initialization clause (:class:`~cfile.core.Declaration`,
                :class:`~cfile.core.MultiDeclaration`, :class:`~cfile.core.Assignment`,
                :class:`~cfile.core.Statement`, :class:`~cfile.core.Element`, or ``str``).
            condition: Optional loop continuation condition expression.
            update: Optional iteration update expression (:class:`~cfile.core.Assignment`,
                :class:`~cfile.core.Statement`, :class:`~cfile.core.Element`, or ``str``).
            body: Loop body (:class:`~cfile.core.Statement` for an unbraced single-line body,
                :class:`~cfile.core.Sequence` for a braced block, or ``None`` for an empty block).

        Returns:
            A new :class:`~cfile.core.ForStatement` instance.
        """
        return core.ForStatement(init, condition, update, body)

    def for_loop(self,
                 init: Any | None = None,
                 condition: Any | None = None,
                 update: Any | None = None,
                 body: Union[core.Statement, core.Sequence, None] = None) -> core.ForStatement:
        """
        Alias for :meth:`for_statement`.

        Args:
            init: Optional initialization clause.
            condition: Optional loop continuation condition expression.
            update: Optional iteration update expression.
            body: Loop body.

        Returns:
            A new :class:`~cfile.core.ForStatement` instance.
        """
        return core.ForStatement(init, condition, update, body)

    def gcc_attribute(self, name: str, *args: Any) -> core.Attribute:
        """
        Creates a GCC/Clang attribute (``__attribute__((<name>[(args)]))``).

        Args:
            name: GCC attribute name (e.g. ``"packed"``, ``"format"``).
            *args: Optional attribute arguments (``str``, ``int``, or :class:`~cfile.core.Element`).

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute(name, args, syntax="gcc")

    def c23_attribute(self, name: str, *args: Any) -> core.Attribute:
        """
        Creates an explicit C23-syntax attribute (``[[<name>[(args)]]]``).

        Args:
            name: C23 attribute token (e.g. ``"nodiscard"``, ``"gnu::packed"``).
            *args: Optional attribute arguments (``str``, ``int``, or :class:`~cfile.core.Element`).

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute(name, args, syntax="c23")

    def attr_nodiscard(self, reason: str | None = None) -> core.Attribute:
        """
        Creates a portable ``nodiscard`` attribute.

        Emits ``[[nodiscard]]`` (or ``[[nodiscard("<reason>")]]``) in ``CStd.C23`` and later,
        and ``__attribute__((warn_unused_result))`` in earlier C standards.

        Args:
            reason: Optional diagnostic reason string (emitted in C23 mode).

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        c23_args = [core.StringLiteral(reason, escape=True)] if reason is not None else []
        return core.Attribute(
            "nodiscard",
            c23_args,
            syntax="portable",
            gcc_name="warn_unused_result",
            gcc_args=[],
        )

    def attr_maybe_unused(self) -> core.Attribute:
        """
        Creates a portable ``maybe_unused`` attribute.

        Emits ``[[maybe_unused]]`` in ``CStd.C23`` and later, and ``__attribute__((unused))``
        in earlier C standards.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("maybe_unused", syntax="portable", gcc_name="unused")

    def attr_deprecated(self, reason: str | None = None) -> core.Attribute:
        """
        Creates a portable ``deprecated`` attribute.

        Emits ``[[deprecated]]`` / ``[[deprecated("<reason>")]]`` in ``CStd.C23`` and later,
        and ``__attribute__((deprecated))`` / ``__attribute__((deprecated("<reason>")))``
        in earlier C standards.

        Args:
            reason: Optional deprecation message string.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        args = [core.StringLiteral(reason, escape=True)] if reason is not None else []
        return core.Attribute("deprecated", args, syntax="portable")

    def attr_noreturn(self) -> core.Attribute:
        """
        Creates a portable ``noreturn`` attribute.

        Emits ``[[noreturn]]`` in ``CStd.C23`` and later, and ``__attribute__((noreturn))``
        in earlier C standards.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("noreturn", syntax="portable")

    def attr_fallthrough(self) -> core.Attribute:
        """
        Creates a portable ``fallthrough`` attribute (typically wrapped in :meth:`statement`).

        Emits ``[[fallthrough]]`` in ``CStd.C23`` and later, and ``__attribute__((fallthrough))``
        in earlier C standards.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("fallthrough", syntax="portable")

    def attr_packed(self) -> core.Attribute:
        """
        Creates a GCC/Clang ``__attribute__((packed))`` attribute.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("packed", syntax="gcc")

    def attr_aligned(self, alignment: int | str | None = None) -> core.Attribute:
        """
        Creates a GCC/Clang ``__attribute__((aligned[(alignment)]))`` attribute.

        Args:
            alignment: Optional alignment in bytes (integer or constant expression string).

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        args = [alignment] if alignment is not None else []
        return core.Attribute("aligned", args, syntax="gcc")

    def attr_section(self, name: str) -> core.Attribute:
        """
        Creates a GCC/Clang ``__attribute__((section("<name>")))`` attribute.

        Args:
            name: Target linker section name (e.g. ``".rodata"``).

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("section", [core.StringLiteral(name, escape=True)], syntax="gcc")

    def attr_weak(self) -> core.Attribute:
        """
        Creates a GCC/Clang ``__attribute__((weak))`` attribute.

        Returns:
            A new :class:`~cfile.core.Attribute` instance.
        """
        return core.Attribute("weak", syntax="gcc")

    def static_assert(self,
                      condition: str | core.Element,
                      message: str | core.StringLiteral | None = None) -> core.StaticAssert:
        """
        Creates a C11 ``_Static_assert`` / C23 ``static_assert`` compile-time assertion statement.

        Emits ``_Static_assert(<condition>, "<message>");`` before ``CStd.C23`` (using ``""``
        when ``message`` is ``None`` for C11/C17 compliance), and ``static_assert(<condition>);``
        or ``static_assert(<condition>, "<message>");`` in ``CStd.C23`` and later.

        Args:
            condition: Compile-time constant expression (``str`` or :class:`~cfile.core.Element`).
            message: Optional diagnostic message string (auto-quoted and C-escaped) or
                :class:`~cfile.core.StringLiteral`.

        Returns:
            A new :class:`~cfile.core.StaticAssert` instance.
        """
        return core.StaticAssert(condition, message)
