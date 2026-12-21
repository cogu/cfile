# Backlog

Planned features and enhancements for upcoming `v0.5.x` releases, listed roughly in priority order.

## 1. Additional Type Qualifiers, Storage Classes & Attributes

* C99 `restrict` pointer qualifier (`void * restrict dst`)
* Additional storage classes / qualifiers (`register`, `_Thread_local` / `thread_local`, `_Atomic`)
* Optional compiler / standard attributes (`__attribute__((packed))`, C23 `[[nodiscard]]`, etc.)

## 2. C11 / C23 Compile-Time Assertions

Convenience support for `_Static_assert(expr, "message");` / `static_assert(expr, "message");`.
