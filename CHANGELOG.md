# Changelog

Notable changes.

## [Unreleased]

## [v0.5.4] - 2026-12-29

### Added

* `CStd` (`IntEnum`: `C89`, `C90`, `C99`, `C11`, `C17`, `C23`) and `StyleOptions.standard` (defaulting to
  `CStd.C99`) for target C standard selection
* `StyleOptions.initializer_brace_spaces` option (defaulting to `False`) to emit spaces inside single-line
  initializer braces (`{ 1, 2 }` and `{ 0 }` instead of `{1, 2}` and `{0}`)
* C99 `restrict` pointer qualifier and C11 `_Atomic` type qualifier (`restrict=True`, `atomic=True`) on `Type`,
  `TypeDef`, `Variable`, `StructMember`, `UnionMember`, and parameter helpers (`Function.make_param`,
  `FunctionPointer.make_param`)
* `register` and `thread_local` storage-class specifiers on `Variable` (`C.variable`, `Function.make_param`,
  `FunctionPointer.make_param`), emitting `_Thread_local` before `CStd.C23` and `thread_local` in `CStd.C23`
* Portable C23 and GCC/Clang attributes via `Attribute` and `attributes=` on `Function`, `Variable`, `Struct`,
  `Union`, `Enum`, `StructMember`, `UnionMember`, and `TypeDef`:
  * Portable standard-aware helpers: `C.attr_nodiscard`, `C.attr_maybe_unused`, `C.attr_deprecated`,
    `C.attr_noreturn`, `C.attr_fallthrough` (emit `[[...]]` in `CStd.C23` and `__attribute__((...))` before C23)
  * GCC/embedded helpers and escape hatches: `C.attr_packed`, `C.attr_aligned`, `C.attr_section`, `C.attr_weak`,
    `C.gcc_attribute`, and `C.c23_attribute`
* C11 / C23 compile-time assertions via `StaticAssert` (`C.static_assert(condition, message=None)`), emitting
  `_Static_assert(...)` before `CStd.C23` and `static_assert(...)` in `CStd.C23`, usable at file scope, inside
  functions, and inside `Struct` / `Union` definitions

### Changed

* Make optional modifier parameters (`const`, `pointer`, `volatile`, `array`, `static`, `extern`, `params`,
  `prefix`, `bit_width`, `comment`, etc.) keyword-only across `Type`, `Variable`, `StructMember`, `UnionMember`,
  `TypeDef`, `Function`, `FunctionPointer`, `Enum`, and their corresponding `CFactory` methods

### Fixed

* Emit portable `{0}` for empty aggregate initializers (`[]`, `{}`, and empty `Initializer`) when
  `StyleOptions.standard < CStd.C23` (passing `-Wpedantic` in C89–C17), while emitting `{}` in `CStd.C23`

## [v0.5.3] - 2026-12-21

### Added

* Multi-line formatted array and struct initializers: `Initializer`, `InitializerEntry`, and `InitializerRow`
  (`C.initializer`, `C.array_initializer`, `C.struct_initializer`, `C.init_entry`, `C.init_row`) supporting
  indented multi-line blocks, `items_per_line` grid wrapping for large arrays, grouped multi-value rows,
  positional and C99 designated (`.field = val` / `[idx] = val`) entries, trailing comments, and nested initializers
* `StyleOptions.designated_initializer_spaces` option to emit spaces around `=` in `dict` designated initializers
* `escape` and `multiline` options (plus `Sequence[str]` segment support) on `StringLiteral` / `C.str_literal` for
  automatic C string escaping and multi-line adjacent C string literal concatenation
* Optional trailing `comment` (`str` or `Comment`) on `StructMember`, `UnionMember`, and `EnumMember` (including
  `Struct.make_member`, `Union.make_member`, `Enum.make_member`, and `CFactory` helpers)
* Allow `Type` / `C.type` to wrap any `DataType` (`TypeDef`, `Struct`, `Union`, `Enum`) in addition to `str` and `Type`
* Re-export `BraceWrapping` and `ShortFunction` from top-level `cfile` package

### Fixed

* Respect `StyleOptions.type_qualifier_order` for east-`const` (`['type', 'const', 'volatile']`) on both pointer
  `Type` instances (`T const *` instead of `T * const`) and non-pointer `Variable`, `StructMember`, `UnionMember`,
  and `TypeDef` declarations (`T const x` instead of `const T x`)
* Trim trailing spaces on blank inner lines in banner `BlockComment` elements (`width > 0`)

## [v0.5.2] - 2026-12-12

### Added

* `ExternCGuard` (`core.Element`) backing `C.extern_c_guard(...)` so it flattens cleanly when nested inside a
  `Sequence` or `C.header_guard(...)`
* Optional `includes` parameter on `C.header_guard(guard, body=None, extern_c=False, includes=None)` to place
  `#include` directives before `extern "C"`
* Convenience factory method `C.typedef_statement(...)` as shorthand for `C.statement(C.declaration(C.typedef(...)))`,
  plus automatic `Declaration` wrapping for anonymous (`name=None`) `Struct`, `Union`, and `Enum` types
* PEP 561 `py.typed` marker so downstream `mypy` / `pyright` users automatically pick up `cfile`'s inline type
  annotations

### Fixed

* Replace invariant `list[...]` parameter annotations with covariant `collections.abc.Sequence[...]` across
  `ArraySpec`, `Struct`, `Union`, `Enum`, `Function`, `FunctionPointer`, `FunctionCall`, `DefineDirective`,
  `EmbedDirective`, `Comment`, `Line`, and `Sequence` so passing typed `list[int]`, `list[StructMember]`, or
  `list[Variable]` variables passes Pyright and Mypy type checking
* Avoid emitting double blank lines when `C.extern_c_guard([])` is given an empty body
* Respect `StyleOptions.brace_wrapping.after_extern_block` (`ALLMAN` vs `ATTACH`) in `ExternCGuard`

## [v0.5.1] - 2026-12-12

### Added

* Multi-dimensional, unsized, and symbolic array specifications (`array` on `Type`, `TypeDef`, `Variable`,
  `StructMember`, and `UnionMember` now accepts `int`, `str`, or `list`/`tuple` of `int | str | None`, e.g.
  `[15, 10]`, `[]`, `"MAX_LEN"`, `[None, 4]`)
* First-class function pointers: `FunctionPointer` (`C.function_pointer`) supported in typedefs, struct/union members,
  variables, arrays, function parameters, and standalone declarations
* `inline` and `variadic` (`...`) support on `Function` / `C.function` (with variadic argument-count validation in
  `FunctionCall`)
* Function-like `#define` macro parameters (`params=...`), multi-line `\` continuation formatting, and `Element`
  expansion bodies (such as `C.do_while(..., 0)` or `C.fn_call(...)`) in `DefineDirective` / `C.define_directive`
* Multi-level pointers (`pointer: bool | int = False`) and composable nested `Type` pointer qualifiers
  (`const uint8* const*`) across all `pointer_alignment` modes
* `volatile: bool = False` qualifier support on `Variable`, `StructMember`, and `UnionMember`
* Struct and union bit-fields (`bit_width: int | None = None` on `StructMember` and `UnionMember`)
* Header ergonomics: optional `body` on `Extern` / `C.extern("C", body=...)`, plus `C.extern_c_guard(body)` and
  `C.header_guard(guard, body, extern_c=False)`
* Allow `Writer.write_str(...)` to render any single `Element` in addition to `Sequence`

### Changed

* Drop Python 3.10 support; require Python 3.11+

### Fixed

* Emit `volatile` qualifiers on `TypeDef` (both pointer and non-pointer declarations)
* Emit `const` (and `volatile`) qualifiers on non-pointer `Variable`, `StructMember`, `UnionMember`, and function
  parameters without duplicating qualifiers already set on `Type`

## [v0.5.0] - 2026-11-27

### Added

* `IfStatement` (`C.if_statement`)
* `SwitchStatement` (`C.switch` / `C.switch_statement`), `SwitchLabel` (`C.switch_label`), and `SwitchDefault`
  (`C.switch_default`)
* Loop statements:
  * `WhileStatement` (`C.while_statement` / `C.while_loop`)
  * `DoWhileStatement` (`C.do_while_statement` / `C.do_while`)
  * `ForStatement` (`C.for_statement` / `C.for_loop`)
* Flow-control statements and labels:
  * `BreakStatement` (`C.break_statement`)
  * `ContinueStatement` (`C.continue_statement`)
  * `GotoStatement` (`C.goto_statement`)
  * `ReturnStatement` (`C.return_statement`)
  * `NamedLabel` (`C.named_label`)
* `Union` (`C.union`) and `UnionMember` (`C.union_member`), anonymous structs and unions (`name=None`), and inline
  nested struct/union declarations
* `Enum` (`C.enum`) and `EnumMember` (`C.enum_member`) with automatic member `prefix` support
* Support nested list initializers and named/designated `dict` initializers (`{"x": 1, "y": 2}` -> `{.x=1, .y=2}`)
  for structs and unions
* Preprocessor directives and generic `C.directive(text)`:
  * `IncludeNextDirective` (`C.include_next_directive`) and `EmbedDirective` (`C.embed_directive`)
  * `UndefDirective` (`C.undef_directive`)
  * `IfDirective` (`C.if_directive`), `ElifDirective` (`C.elif_directive`), `ElifdefDirective`
    (`C.elifdef_directive`), `ElifndefDirective` (`C.elifndef_directive`), and `ElseDirective` (`C.else_directive`)
  * `LineDirective` (`C.line_directive`), `ErrorDirective` (`C.error_directive`), `WarningDirective`
    (`C.warning_directive`), and `PragmaDirective` (`C.pragma_directive`)
* Automatic preprocessor directive indentation options in `StyleOptions` (`indent_pp_directives: PPDirectiveIndent`
  and `pp_indent_width`) with top-level include-guard detection
* Support passing a `Function` object directly to `FunctionCall` / `C.fn_call` with argument count validation
* Support passing a function body (`Sequence`) directly as the second argument (`content`) of `Declaration` /
  `C.declaration`
* Convenience factory method `C.declaration_statement(element, content=None)` as shorthand for
  `C.statement(C.declaration(element, content))`
* Multi-variable declarations and comma-chained statements:
  * `MultiDeclaration` (`C.multi_declaration(*items)` and `C.multi_declaration_statement(*items)`)
  * `C.multi_statement(*expressions)` for comma-separated expressions in standalone statements and `for`-loop headers
* Support `Element` initializers (such as `FunctionCall`) in variable `Declaration`
* `__str__` helper on `Variable`, `StructMember`, `Function`, `TypeDef`, `NamedLabel`, and `EnumMember` returning the
  identifier name
* Package version attribute `cfile.__version__`
* Style options:
  * `BraceWrapping.after_control_statement`
  * `StyleOptions.indent_case_labels`
  * `StyleOptions.indent_case_blocks`
  * `StyleOptions.indent_goto_labels`

### Changed

* Retire `core.Block` and `C.block()` in favor of `core.Sequence` and `C.sequence()` (brace wrapping is determined
  automatically from context)
* Replace `adjust` on `Comment`, `LineComment` (`C.line_comment`), and `BlockComment` (`C.block_comment`) with
  `padding: int = 1`, `margin: int = 1`, and `absolute: bool = False`, plus multi-line alignment support
* Rename `func_call` to `fn_call` and `func_return` to `fn_return` (keeping old names as aliases)
* Refactor preprocessor directive factory methods and indentation:
  * Rename existing directive factory methods to `*_directive` (`include_directive`, `define_directive`,
    `ifdef_directive`, `ifndef_directive`, `endif_directive`)
  * Replace `sys_include` with `include_directive(path_to_file, sys=True)`
  * Remove manual `adjust` parameter in favor of `StyleOptions.indent_pp_directives`
* Make `StyleOptions` optional when initializing `Writer` (defaults to `StyleOptions()`)
* Make `expression` optional in `FunctionReturn` / `C.fn_return` to support void `return`
* Allow `Sequence` (`C.sequence`) to accept optional initial element(s)
* Trim trailing newline by default in `Writer.write_str`
* Emit `str` values in `Declaration` initializers as unquoted C expressions (use `C.str_literal` for quoted strings)

## [v0.4.0] - 2024-03-28

### Changed

* Improved readability of example code

## [v0.3.2]

**Until v0.3.1:** Variables, functions and types were implicitly declared.

**From v0.3.2:** Variables, functions and types needs explicit declaration.

Due to a major design flaw in previous versions, breaking compatibility was necessary.

### Removed

* StuctRef (struct references).

### Added

* Declaration element
* Constructor for `Function` takes an optional params argument.

### Changed

* Variables, functions, structs are no longer implicitly declared.
  * Use explicit element `Declaration` for all declarations.
* Method `FunctionCall.add_arg` renamed to `FunctionCall.append`.

## [v0.3.1]

### Added

* Support struct declaratios and struct references

## [v0.3.0]

* New code base
  * New core and factory modules
  * New writer module with formatting options
  * Annotate code with modern type hints
* Added unit tests
* Enabled linting with Pylint and flake8
