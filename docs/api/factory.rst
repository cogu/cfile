CFactory (``cfile.factory``)
============================

:class:`~cfile.factory.CFactory` is the primary factory interface for constructing C code elements.

Method Overview by Category
---------------------------

Sequences
~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.sequence`
     - Creates a sequence of code elements (automatically wrapped in ``{ ... }`` when used as a function, branch, loop, or nested block body).

Data Types, Structs & Typedefs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.type`
     - Creates a C data type reference (with optional ``const``, ``pointer``, ``volatile``, ``array``).
   * - :meth:`~cfile.factory.CFactory.struct`
     - Creates a C ``struct`` type entity.
   * - :meth:`~cfile.factory.CFactory.struct_member`
     - Creates a struct member field.
   * - :meth:`~cfile.factory.CFactory.union`
     - Creates a C ``union`` type entity.
   * - :meth:`~cfile.factory.CFactory.union_member`
     - Creates a union member field.
   * - :meth:`~cfile.factory.CFactory.enum`
     - Creates a C ``enum`` type entity (with optional ``prefix`` for member names).
   * - :meth:`~cfile.factory.CFactory.enum_member`
     - Creates an ``enum`` member constant.
   * - :meth:`~cfile.factory.CFactory.typedef`
     - Creates a ``typedef`` type alias entity.
   * - :meth:`~cfile.factory.CFactory.typedef_statement`
     - Shorthand for ``C.statement(C.declaration(C.typedef(...)))``.

Variables, Functions & Declarations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.variable`
     - Creates a C variable entity.
   * - :meth:`~cfile.factory.CFactory.function`
     - Creates a C function entity (with optional ``inline`` and ``variadic`` support).
   * - :meth:`~cfile.factory.CFactory.function_pointer`
     - Creates a C function pointer type or named declarator (e.g. ``void (*handler)(void* ctx)``).
   * - :meth:`~cfile.factory.CFactory.declaration`
     - Wraps a variable, function, struct, or typedef to emit its full C declaration.
   * - :meth:`~cfile.factory.CFactory.declaration_statement`
     - Shorthand for ``C.statement(C.declaration(element, content))``.
   * - :meth:`~cfile.factory.CFactory.multi_declaration`
     - Declares multiple variables of the same base type in a single comma-separated declaration.
   * - :meth:`~cfile.factory.CFactory.multi_declaration_statement`
     - Shorthand for ``C.statement(C.multi_declaration(*items))``.

Attributes
~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.gcc_attribute`
     - Creates a GCC/Clang ``__attribute__((...))`` attribute.
   * - :meth:`~cfile.factory.CFactory.c23_attribute`
     - Creates an explicit C23 ``[[...]]`` attribute.
   * - :meth:`~cfile.factory.CFactory.attr_nodiscard`
     - Portable ``nodiscard`` attribute (``[[nodiscard]]`` in C23, ``__attribute__((warn_unused_result))`` before C23).
   * - :meth:`~cfile.factory.CFactory.attr_maybe_unused`
     - Portable ``maybe_unused`` attribute (``[[maybe_unused]]`` in C23, ``__attribute__((unused))`` before C23).
   * - :meth:`~cfile.factory.CFactory.attr_deprecated`
     - Portable ``deprecated`` attribute with optional reason string.
   * - :meth:`~cfile.factory.CFactory.attr_noreturn`
     - Portable ``noreturn`` attribute.
   * - :meth:`~cfile.factory.CFactory.attr_fallthrough`
     - Portable ``fallthrough`` attribute for ``switch`` cases.
   * - :meth:`~cfile.factory.CFactory.attr_packed`
     - Creates ``__attribute__((packed))``.
   * - :meth:`~cfile.factory.CFactory.attr_aligned`
     - Creates ``__attribute__((aligned[(alignment)]))``.
   * - :meth:`~cfile.factory.CFactory.attr_section`
     - Creates ``__attribute__((section("<name>")))``.
   * - :meth:`~cfile.factory.CFactory.attr_weak`
     - Creates ``__attribute__((weak))``.

Statements, Expressions & Control Flow
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.statement`
     - Wraps an expression or declaration in a semicolon-terminated statement.
   * - :meth:`~cfile.factory.CFactory.multi_statement`
     - Creates a semicolon-terminated statement containing multiple comma-separated expressions.
   * - :meth:`~cfile.factory.CFactory.assignment`
     - Creates an assignment expression (``<lhs> = <rhs>``).
   * - :meth:`~cfile.factory.CFactory.fn_call`
     - Creates a function call expression (accepts a function name or :class:`~cfile.core.Function`).
   * - :meth:`~cfile.factory.CFactory.fn_return`
     - Creates a ``return`` expression (to be wrapped in :meth:`~cfile.factory.CFactory.statement`).
   * - :meth:`~cfile.factory.CFactory.return_statement`
     - Creates a complete semicolon-terminated ``return`` statement.
   * - :meth:`~cfile.factory.CFactory.static_assert`
     - Creates a C11 ``_Static_assert`` / C23 ``static_assert`` compile-time assertion statement.
   * - :meth:`~cfile.factory.CFactory.if_statement`
     - Creates an ``if / else if / else`` statement.
   * - :meth:`~cfile.factory.CFactory.switch`
     - Creates a ``switch (<expression>)`` statement.
   * - :meth:`~cfile.factory.CFactory.switch_label`
     - Creates a ``case <value>:`` label inside a ``switch`` body.
   * - :meth:`~cfile.factory.CFactory.switch_default`
     - Creates a ``default:`` label inside a ``switch`` body.
   * - :meth:`~cfile.factory.CFactory.while_statement`
     - Creates a ``while (<condition>)`` loop statement (alias: :meth:`~cfile.factory.CFactory.while_loop`).
   * - :meth:`~cfile.factory.CFactory.do_while_statement`
     - Creates a ``do ... while (<condition>);`` loop statement (alias: :meth:`~cfile.factory.CFactory.do_while`).
   * - :meth:`~cfile.factory.CFactory.for_statement`
     - Creates a ``for (<init>; <condition>; <update>)`` loop statement (alias: :meth:`~cfile.factory.CFactory.for_loop`).
   * - :meth:`~cfile.factory.CFactory.break_statement`
     - Creates a ``break;`` statement.
   * - :meth:`~cfile.factory.CFactory.continue_statement`
     - Creates a ``continue;`` statement.
   * - :meth:`~cfile.factory.CFactory.goto_statement`
     - Creates a ``goto <label>;`` statement.
   * - :meth:`~cfile.factory.CFactory.named_label`
     - Creates a named target label (``<name>:``) for ``goto`` statements.
   * - :meth:`~cfile.factory.CFactory.str_literal`
     - Creates a double-quoted C string literal (single-line or multi-line concatenated, with optional C escaping).
   * - :meth:`~cfile.factory.CFactory.initializer`
     - Creates a formatted single-line or multi-line brace-enclosed array or struct initializer (``{ ... }``).
   * - :meth:`~cfile.factory.CFactory.array_initializer`
     - Shorthand for :meth:`~cfile.factory.CFactory.initializer` for array initializers (with optional ``items_per_line`` wrapping).
   * - :meth:`~cfile.factory.CFactory.struct_initializer`
     - Shorthand for :meth:`~cfile.factory.CFactory.initializer` for positional or designated struct/union initializers.
   * - :meth:`~cfile.factory.CFactory.init_entry`
     - Creates an initializer entry with an optional C99 field/index designator and trailing comment.
   * - :meth:`~cfile.factory.CFactory.init_row`
     - Groups multiple flat array values onto a single initializer line with an optional trailing comment.

Comments, Lines & Whitespace
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.line_comment`
     - Creates a single-line comment (``// ...``).
   * - :meth:`~cfile.factory.CFactory.block_comment`
     - Creates a block comment (``/* ... */``).
   * - :meth:`~cfile.factory.CFactory.line`
     - Creates a single line of code without a trailing semicolon.
   * - :meth:`~cfile.factory.CFactory.blank`
     - Creates a blank line element.
   * - :meth:`~cfile.factory.CFactory.whitespace`
     - Creates horizontal whitespace of a given width.

Preprocessor Directives
~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Method
     - Description
   * - :meth:`~cfile.factory.CFactory.directive`
     - Creates a custom preprocessor directive (``#<text>``).
   * - :meth:`~cfile.factory.CFactory.include_directive`
     - Creates an ``#include "path"`` or ``#include <path>`` directive (via ``sys=True``).
   * - :meth:`~cfile.factory.CFactory.include_next_directive`
     - Creates an ``#include_next "path"`` or ``#include_next <path>`` directive (via ``sys=True``).
   * - :meth:`~cfile.factory.CFactory.embed_directive`
     - Creates a C23 ``#embed "path"`` or ``#embed <path>`` directive with optional parameters.
   * - :meth:`~cfile.factory.CFactory.define_directive`
     - Creates a ``#define <left> [right]`` directive.
   * - :meth:`~cfile.factory.CFactory.undef_directive`
     - Creates an ``#undef <identifier>`` directive.
   * - :meth:`~cfile.factory.CFactory.if_directive`
     - Creates an ``#if <expression>`` directive.
   * - :meth:`~cfile.factory.CFactory.ifdef_directive`
     - Creates an ``#ifdef <identifier>`` directive.
   * - :meth:`~cfile.factory.CFactory.ifndef_directive`
     - Creates an ``#ifndef <identifier>`` directive.
   * - :meth:`~cfile.factory.CFactory.elif_directive`
     - Creates an ``#elif <expression>`` directive.
   * - :meth:`~cfile.factory.CFactory.elifdef_directive`
     - Creates a C23 ``#elifdef <identifier>`` directive.
   * - :meth:`~cfile.factory.CFactory.elifndef_directive`
     - Creates a C23 ``#elifndef <identifier>`` directive.
   * - :meth:`~cfile.factory.CFactory.else_directive`
     - Creates an ``#else`` directive.
   * - :meth:`~cfile.factory.CFactory.endif_directive`
     - Creates an ``#endif`` directive.
   * - :meth:`~cfile.factory.CFactory.line_directive`
     - Creates a ``#line <number> ["<filename>"]`` directive.
   * - :meth:`~cfile.factory.CFactory.error_directive`
     - Creates an ``#error [message]`` directive.
   * - :meth:`~cfile.factory.CFactory.warning_directive`
     - Creates a ``#warning [message]`` directive.
   * - :meth:`~cfile.factory.CFactory.pragma_directive`
     - Creates a ``#pragma [tokens]`` directive.
   * - :meth:`~cfile.factory.CFactory.extern`
     - Creates an ``extern "<language>"`` linkage specification (with optional braced body).
   * - :meth:`~cfile.factory.CFactory.extern_c_guard`
     - Wraps a header body in ``#ifdef __cplusplus`` / ``extern "C"`` guards.
   * - :meth:`~cfile.factory.CFactory.header_guard`
     - Creates a complete include-guarded header sequence (optionally with ``extern "C"`` guards).

Class Reference
---------------

.. autoclass:: cfile.factory.CFactory
   :members:
   :show-inheritance:
