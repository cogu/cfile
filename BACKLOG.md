# Backlog

Planned features and enhancements for upcoming `v0.5.x` releases, listed roughly in priority order.

## 1. Multi-Line Formatted Initializers

Add formatting support for wrapping and indenting large array and struct initializers (such as generated `const` lookup tables or arrays of structs) across multiple lines instead of emitting everything on a single line.

## 2. Trailing Comments on Struct, Union & Enum Members

Allow attaching optional `Comment` objects to `StructMember`, `UnionMember`, and `EnumMember` so aligned inline comments work inside struct, union, and enum declarations:

```c
typedef enum color_tag {
    COLOR_RED = 0,  // Red color
    COLOR_GREEN,    // Green color
    COLOR_BLUE      // Blue color
} color_t;
```

## 3. Additional Type Qualifiers, Storage Classes & Attributes

* C99 `restrict` pointer qualifier (`void * restrict dst`)
* Additional storage classes / qualifiers (`register`, `_Thread_local` / `thread_local`, `_Atomic`)
* Optional compiler / standard attributes (`__attribute__((packed))`, C23 `[[nodiscard]]`, etc.)

## 4. C11 / C23 Compile-Time Assertions

Convenience support for `_Static_assert(expr, "message");` / `static_assert(expr, "message");`.
