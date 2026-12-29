Types, Structs, Unions & Enums
==============================

Forward vs. Full Struct Declarations
------------------------------------

Placing a :class:`~cfile.core.Struct` directly inside ``C.statement(...)`` emits a forward declaration
(``struct mystruct;``), while wrapping it in ``C.declaration_statement(...)`` (or ``C.statement(C.declaration(...))``)
emits the complete struct definition:

.. literalinclude:: ../../examples/forward_declared_struct.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/forward_declared_struct.c
   :language: c

Typedef Structs
---------------

Wrap a struct ``C.declaration(...)`` inside ``C.typedef(...)`` to generate a ``typedef struct`` declaration:

.. literalinclude:: ../../examples/typedef_struct.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/typedef_struct.c
   :language: c

Struct Initializers
-------------------

Pass a Python ``list`` (positional initializer) or ``dict`` (C99 designated initializer) as the second
argument to ``C.declaration(...)`` or ``C.declaration_statement(...)``:

.. literalinclude:: ../../examples/struct_initializer.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/struct_initializer.c
   :language: c

Unions
------

Declare C ``union`` types with :meth:`~cfile.factory.CFactory.union` and
:meth:`~cfile.factory.CFactory.union_member`, and initialize variables using positional lists or
designated dictionaries:

.. literalinclude:: ../../examples/union.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/union.c
   :language: c

Nested Structs, Anonymous Unions & Designated Initializers
----------------------------------------------------------

Nest inline ``struct`` or anonymous ``union`` declarations inside an outer ``struct`` by passing
``C.declaration(...)`` as a member's ``data_type``, and initialize them with nested lists or dicts:

.. literalinclude:: ../../examples/nested_struct.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/nested_struct.c
   :language: c

Enumerations with Automatic Member Prefixes
-------------------------------------------

Use :meth:`~cfile.factory.CFactory.enum` and :meth:`~cfile.core.Enum.make_member` (or pass a ``list`` /
``dict`` of members) to define C enumerations. Setting ``prefix`` automatically prepends the prefix to
every enumerator both in the declaration and wherever an :class:`~cfile.core.EnumMember` is referenced:

.. literalinclude:: ../../examples/enumeration.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/enumeration.c
   :language: c

Arrays, Multi-Level Pointers & Bit-Fields
-----------------------------------------

The ``array`` argument accepts fixed integers (``array=8``), symbolic strings (``array="MAX_LEN"``),
unsized arrays (``array=[]`` or ``array=""``), or multi-dimensional lists/tuples (``array=[4, 8]``).
The ``pointer`` argument accepts ``bool`` or an integer indirection depth (e.g. ``pointer=2`` for ``**``),
and struct/union members accept ``bit_width`` for C bit-fields:

.. literalinclude:: ../../examples/arrays_and_bitfields.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/arrays_and_bitfields.c
   :language: c

Formatted Multi-Line Initializers & ``typedef_statement``
---------------------------------------------------------

Use :meth:`~cfile.factory.CFactory.typedef_statement` as a shorthand for
``C.statement(C.declaration(C.typedef(...)))`` — anonymous structs, unions, and enums
(``name=None``) are automatically wrapped in :class:`~cfile.core.Declaration`.

For readable multi-line table and struct data, use :meth:`~cfile.factory.CFactory.struct_initializer`,
:meth:`~cfile.factory.CFactory.array_initializer` (with optional ``items_per_line`` wrapping), and
:meth:`~cfile.factory.CFactory.init_entry` / :meth:`~cfile.factory.CFactory.init_row` for trailing
comments. Enable :attr:`~cfile.style.StyleOptions.initializer_brace_spaces` to pad single-line
initializers like ``{ 0 }`` or ``{ 1, 2 }``:

.. literalinclude:: ../../examples/formatted_initializers.py
   :language: python
   :start-at: import cfile

Output:

.. literalinclude:: ../../examples/expected/formatted_initializers.c
   :language: c
