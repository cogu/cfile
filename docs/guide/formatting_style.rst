Formatting & Style Options
==========================

**cfile** decouples code generation from formatting through :class:`~cfile.style.StyleOptions`,
inspired by ``clang-format``. The same :class:`~cfile.core.Sequence` can be rendered in multiple
C coding styles simply by passing a different :class:`~cfile.style.StyleOptions` instance to
:class:`~cfile.writer.Writer`.

Key Style Options
-----------------

* :attr:`~cfile.style.StyleOptions.break_before_braces`: Preset brace placement
  (:attr:`~cfile.style.BreakBeforeBraces.ALLMAN`, :attr:`~cfile.style.BreakBeforeBraces.ATTACH`,
  :attr:`~cfile.style.BreakBeforeBraces.LINUX`, or :attr:`~cfile.style.BreakBeforeBraces.CUSTOM` with
  a custom :class:`~cfile.style.BraceWrapping`).
* :attr:`~cfile.style.StyleOptions.pointer_alignment`: Placement of ``*`` in pointer declarations
  (:attr:`~cfile.style.Alignment.LEFT`, :attr:`~cfile.style.Alignment.RIGHT`, or
  :attr:`~cfile.style.Alignment.MIDDLE`).
* :attr:`~cfile.style.StyleOptions.indent_width` / :attr:`~cfile.style.StyleOptions.indent_char`:
  Indentation width (default ``4``) and character (default ``" "``).
* :attr:`~cfile.style.StyleOptions.indent_case_labels`,
  :attr:`~cfile.style.StyleOptions.indent_case_blocks`, and
  :attr:`~cfile.style.StyleOptions.indent_goto_labels`: Fine-grained control over ``switch`` and
  ``goto`` label indentation.
* :attr:`~cfile.style.StyleOptions.indent_pp_directives` and
  :attr:`~cfile.style.StyleOptions.pp_indent_width`: Preprocessor conditional indentation
  (:attr:`~cfile.style.PPDirectiveIndent.NONE`, :attr:`~cfile.style.PPDirectiveIndent.AFTER_HASH`, or
  :attr:`~cfile.style.PPDirectiveIndent.BEFORE_HASH`).
* :attr:`~cfile.style.StyleOptions.designated_initializer_spaces` and
  :attr:`~cfile.style.StyleOptions.initializer_brace_spaces`: Spaces around ``=`` in ``dict``
  designated initializers (``.x = 1``) and inside single-line initializer braces (``{ 1, 2 }``,
  ``{ 0 }``).
* :attr:`~cfile.style.StyleOptions.standard`: Target C language standard
  (:class:`~cfile.style.CStd`, defaulting to :attr:`~cfile.style.CStd.C99`), controlling
  standard-dependent syntax such as empty aggregate initializers, ``thread_local``,
  ``static_assert``, and portable attributes.

Example: Linux Kernel Brace Style with Right-Aligned Pointers
-------------------------------------------------------------

In :attr:`~cfile.style.BreakBeforeBraces.LINUX` style, function opening braces are placed on a new
line while control-flow braces (``if``, ``else``, ``for``, ``while``, ``switch``) stay attached on
the same line:

.. literalinclude:: ../../examples/formatting_style.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/formatting_style.c
   :language: c

Target C Standard (``CStd``) & Portable Attributes
--------------------------------------------------

Passing a :class:`~cfile.style.CStd` value (``C89``, ``C90``, ``C99``, ``C11``, ``C17``, or
``C23``) to :class:`~cfile.style.StyleOptions` lets the exact same :class:`~cfile.core.Sequence`
render standard-appropriate syntax automatically:

* **Portable attributes** (:meth:`~cfile.factory.CFactory.attr_nodiscard`,
  :meth:`~cfile.factory.CFactory.attr_maybe_unused`,
  :meth:`~cfile.factory.CFactory.attr_deprecated`, :meth:`~cfile.factory.CFactory.attr_noreturn`,
  and :meth:`~cfile.factory.CFactory.attr_fallthrough`) emit GCC/Clang ``__attribute__((...))``
  syntax before C23 and standard ``[[...]]`` syntax in :attr:`~cfile.style.CStd.C23`. Explicit
  GCC attributes such as :meth:`~cfile.factory.CFactory.attr_packed` always emit
  ``__attribute__((...))``.
* **Empty aggregate initializers** (``[]``, ``{}``, or ``C.array_initializer([])``) emit portable
  ``{0}`` before C23 and ``{}`` in :attr:`~cfile.style.CStd.C23`.
* **Thread-local storage** (``thread_local=True``) emits ``_Thread_local`` before C23 and
  ``thread_local`` in :attr:`~cfile.style.CStd.C23`.
* **Compile-time assertions** (:meth:`~cfile.factory.CFactory.static_assert`) emit
  ``_Static_assert(...)`` before C23 and ``static_assert(...)`` in :attr:`~cfile.style.CStd.C23`.

The example below builds one ``Sequence`` and renders it with both ``CStd.C11`` and ``CStd.C23``:

.. literalinclude:: ../../examples/c_standards_and_attributes.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/c_standards_and_attributes.c
   :language: c

For the full list of options, see :doc:`../api/style`.
