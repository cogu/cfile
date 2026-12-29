"""Unit tests for types, typedefs, pointers, arrays, qualifiers, and storage classes."""

import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import cfile.core as core  # noqa: E402
import cfile.style as style  # noqa: E402
import cfile  # noqa: E402


class TestTypeDeclarations(unittest.TestCase):
    def test_basic_int(self):
        element = core.Declaration(core.Type("int"))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int")

    def test_const_int(self):
        element = core.Declaration(core.Type("int", const=True))
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int")

    def test_basic_int_ptr_left_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int*")

    def test_basic_int_ptr_right_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *")

    def test_basic_int_ptr_middle_align(self):
        element = core.Declaration(core.Type("int", pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int *")

    def test_const_int_ptr_left_align(self):
        element = core.Declaration(core.Type("int", const=True, pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int*")

    def test_const_int_ptr_right_align(self):
        element = core.Declaration(core.Type("int", const=True, pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "const int *")

    def test_nested_ptr_to_int_ptr__left_align(self):
        element = core.Declaration(core.Type(core.Type("int", pointer=True), pointer=True))
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        output = writer.write_str_elem(element)
        self.assertEqual(output, "int**")


class TestTypedef(unittest.TestCase):

    def test_type_is_int(self):
        datatype = core.TypeDef("MyInt", "int")
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int MyInt")

    def test_type_is_const_int(self):
        datatype = core.TypeDef("MyConstInt", "int", const=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef const int MyConstInt")

    def test_type_is_int_ptr(self):
        datatype = core.TypeDef("MyIntPtr", "int", pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int* MyIntPtr")

    def test_type_is_int_ptr__right_align(self):
        datatype = core.TypeDef("MyIntPtr", "int", pointer=True)
        writer = cfile.Writer(
            cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int *MyIntPtr")

    def test_type_is_int__typedf_is_ptr(self):
        datatype = core.TypeDef("MyIntPtr", core.Type("int"), pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int* MyIntPtr")

    def test_type_is_int_ptr__typedef_is_ptr_left_align(self):
        datatype = core.TypeDef("MyIntPtrPtr", core.Type("int", pointer=True), pointer=True)
        writer = cfile.Writer(cfile.StyleOptions())
        output = writer.write_str_elem(core.Declaration(datatype))
        self.assertEqual(output, "typedef int** MyIntPtrPtr")


class TestQualifiersAndBugFixes(unittest.TestCase):

    def test_volatile_on_typedef_non_pointer_and_pointer(self):
        C = cfile.CFactory()
        td_val = C.typedef("V_T", "uint8", volatile=True)
        td_cv_val = C.typedef("CV_T", "uint8", const=True, volatile=True)
        td_ptr = C.typedef(
            "P_T",
            C.type("uint8", const=True, volatile=True),
            pointer=True,
            const=True,
            volatile=True,
        )

        left_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_writer = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        self.assertEqual("typedef volatile uint8 V_T;", left_writer.write_str(C.declaration_statement(td_val)))
        self.assertEqual(
            "typedef const volatile uint8 CV_T;",
            left_writer.write_str(C.declaration_statement(td_cv_val)),
        )
        self.assertEqual(
            "typedef const volatile uint8* const volatile P_T;",
            left_writer.write_str(C.declaration_statement(td_ptr)),
        )
        self.assertEqual(
            "typedef const volatile uint8 *const volatile P_T;",
            right_writer.write_str(C.declaration_statement(td_ptr)),
        )
        self.assertEqual(
            "typedef const volatile uint8 * const volatile P_T;",
            mid_writer.write_str(C.declaration_statement(td_ptr)),
        )

    def test_const_and_volatile_on_non_pointer_variable_struct_union_and_param(self):
        C = cfile.CFactory()
        writer = cfile.Writer()

        x = C.variable("x", "uint8", const=True)
        y = C.variable("y", "uint8", volatile=True)
        z = C.variable("z", "uint8", const=True, volatile=True)
        no_dup = C.variable("nd", C.type("uint8", const=True, volatile=True), const=True, volatile=True)
        self.assertEqual("const uint8 x;", writer.write_str(C.declaration_statement(x)))
        self.assertEqual("volatile uint8 y;", writer.write_str(C.declaration_statement(y)))
        self.assertEqual("const volatile uint8 z;", writer.write_str(C.declaration_statement(z)))
        self.assertEqual("const volatile uint8 nd;", writer.write_str(C.declaration_statement(no_dup)))

        fn = C.function("rte_run", "void", params=[C.variable("self", "Rte_Instance", const=True)])
        self.assertEqual("void rte_run(const Rte_Instance self);", writer.write_str(C.declaration_statement(fn)))

        s = C.struct("regs_t", members=[
            C.struct_member("status", "uint32", volatile=True),
            C.struct_member("config", "uint32", const=True),
            C.struct_member("reg_ptr", "uint32", pointer=True, const=True, volatile=True),
        ])
        expected_struct = "\n".join([
            "struct regs_t",
            "{",
            "    volatile uint32 status;",
            "    const uint32 config;",
            "    uint32* const volatile reg_ptr;",
            "};",
        ])
        self.assertEqual(expected_struct, writer.write_str(C.declaration_statement(s)))

        u = C.union("raw_u", members=[
            C.union_member("b", "uint8", const=True, volatile=True),
        ])
        expected_union = "\n".join([
            "union raw_u",
            "{",
            "    const volatile uint8 b;",
            "};",
        ])
        self.assertEqual(expected_union, writer.write_str(C.declaration_statement(u)))

    def test_pointer_qualifiers_on_variable_all_alignments(self):
        C = cfile.CFactory()
        p = C.variable("p", "uint8", pointer=True, const=True, volatile=True)
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        self.assertEqual("uint8* const volatile p;", left_w.write_str(C.declaration_statement(p)))
        self.assertEqual("uint8 *const volatile p;", right_w.write_str(C.declaration_statement(p)))
        self.assertEqual("uint8 * const volatile p;", mid_w.write_str(C.declaration_statement(p)))


class TestArraysAndMultiLevelPointers(unittest.TestCase):

    def test_multi_dimensional_unsized_and_symbolic_arrays(self):
        C = cfile.CFactory()
        writer = cfile.Writer()

        td_2d = C.typedef("ArrArrD", "uint8", array=[15, 10])
        self.assertEqual("typedef uint8 ArrArrD[15][10];", writer.write_str(C.declaration_statement(td_2d)))

        v_sym = C.variable("name", "char", array="MAX_LEN")
        v_empty_str = C.variable("table1", "uint8", const=True, extern=True, array="")
        v_empty_list = C.variable("table2", "uint8", const=True, extern=True, array=[])
        v_none_list = C.variable("table3", "uint8", array=[None])
        v_partial = C.variable("rows", "int", array=[None, 4])
        v_sym_2d = C.variable("grid", "uint8", array=["ROWS", "COLS"])

        self.assertEqual("char name[MAX_LEN];", writer.write_str(C.declaration_statement(v_sym)))
        self.assertEqual("extern const uint8 table1[];", writer.write_str(C.declaration_statement(v_empty_str)))
        self.assertEqual("extern const uint8 table2[];", writer.write_str(C.declaration_statement(v_empty_list)))
        self.assertEqual("uint8 table3[];", writer.write_str(C.declaration_statement(v_none_list)))
        self.assertEqual("int rows[][4];", writer.write_str(C.declaration_statement(v_partial)))
        self.assertEqual("uint8 grid[ROWS][COLS];", writer.write_str(C.declaration_statement(v_sym_2d)))

        pkt = C.struct("packet_t", members=[
            C.struct_member("matrix", "uint8", array=(4, 8)),
            C.struct_member("payload", "uint8", array=[]),
        ])
        expected_pkt = "\n".join([
            "struct packet_t",
            "{",
            "    uint8 matrix[4][8];",
            "    uint8 payload[];",
            "};",
        ])
        self.assertEqual(expected_pkt, writer.write_str(C.declaration_statement(pkt)))

        with self.assertRaises(TypeError):
            C.variable("bad", "int", array=True)  # type: ignore[arg-type]

    def test_multi_level_pointers(self):
        C = cfile.CFactory()
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        v_pp = C.variable("buf", C.type("uint8", const=True), pointer=2)
        self.assertEqual("const uint8** buf;", left_w.write_str(C.declaration_statement(v_pp)))
        self.assertEqual("const uint8 **buf;", right_w.write_str(C.declaration_statement(v_pp)))
        self.assertEqual("const uint8 ** buf;", mid_w.write_str(C.declaration_statement(v_pp)))

        v_nested_var = C.variable("pp", C.type("uint8", const=True, pointer=True), pointer=True)
        self.assertEqual("const uint8** pp;", left_w.write_str(C.declaration_statement(v_nested_var)))
        self.assertEqual("const uint8 **pp;", right_w.write_str(C.declaration_statement(v_nested_var)))

        t_const_ptr_ptr = C.type(C.type("uint8", const=True, pointer=True), const=True, pointer=True)
        self.assertEqual("const uint8* const*", left_w.write_str(C.declaration(t_const_ptr_ptr)))
        self.assertEqual("const uint8 *const *", right_w.write_str(C.declaration(t_const_ptr_ptr)))
        self.assertEqual("const uint8 * const *", mid_w.write_str(C.declaration(t_const_ptr_ptr)))

        v_const_ptr_ptr = C.variable("p", t_const_ptr_ptr)
        self.assertEqual("const uint8* const* p;", left_w.write_str(C.declaration_statement(v_const_ptr_ptr)))
        self.assertEqual("const uint8 *const *p;", right_w.write_str(C.declaration_statement(v_const_ptr_ptr)))

        with self.assertRaises(ValueError):
            C.variable("bad", "int", pointer=-1)


class TestEastConstAndDataTypeWrapping(unittest.TestCase):

    def _east_writer(self, pointer_alignment: style.Alignment = style.Alignment.RIGHT) -> cfile.Writer:
        return cfile.Writer(
            cfile.StyleOptions(
                indent_width=2,
                pointer_alignment=pointer_alignment,
                type_qualifier_order=["type", "const", "volatile"],
            )
        )

    def test_east_const_on_pointer_and_non_pointer_declarations(self) -> None:
        C = cfile.CFactory()
        right_w = self._east_writer(style.Alignment.RIGHT)
        left_w = self._east_writer(style.Alignment.LEFT)

        # Type with pointer=True must keep const on the pointed-to base type (before *)
        ptr_to_const = C.type("uint8_t", const=True, pointer=True)
        self.assertEqual("uint8_t const *", right_w.write_str(C.declaration(ptr_to_const)))
        self.assertEqual("uint8_t const*", left_w.write_str(C.declaration(ptr_to_const)))

        v_ptr = C.variable("buf", ptr_to_const)
        self.assertEqual("uint8_t const *buf;", right_w.write_str(C.declaration_statement(v_ptr)))
        self.assertEqual("uint8_t const* buf;", left_w.write_str(C.declaration_statement(v_ptr)))

        # Const pointer to const uint8_t
        v_const_ptr = C.variable("p", C.type("uint8_t", const=True), pointer=True, const=True)
        self.assertEqual("uint8_t const *const p;", right_w.write_str(C.declaration_statement(v_const_ptr)))
        self.assertEqual("uint8_t const* const p;", left_w.write_str(C.declaration_statement(v_const_ptr)))

        # Non-pointer Variable, MultiDeclaration, TypeDef, StructMember, and Struct/TypeDef references
        rc_var = C.variable("rc", "apx_error_t", const=True)
        self.assertEqual("apx_error_t const rc;", right_w.write_str(C.declaration_statement(rc_var)))

        cv_var = C.variable("reg", C.type("uint32_t", volatile=True), const=True)
        self.assertEqual("uint32_t const volatile reg;", right_w.write_str(C.declaration_statement(cv_var)))

        a_var = C.variable("a", "int", const=True)
        b_var = C.variable("b", "int", const=True)
        self.assertEqual(
            "int const a = 1, b = 2;",
            right_w.write_str(C.multi_declaration_statement((a_var, 1), (b_var, 2))),
        )

        desc_td = C.typedef("apx_static_node_desc_t", "struct apx_static_node_desc_tag")
        desc_var = C.variable("m_node_desc", desc_td, static=True, const=True)
        self.assertEqual(
            "static apx_static_node_desc_t const m_node_desc;",
            right_w.write_str(C.declaration_statement(desc_var)),
        )

        st = C.struct("point_tag", [C.struct_member("x", "int", const=True)])
        self.assertEqual(
            "struct point_tag const pt;",
            right_w.write_str(C.declaration_statement(C.variable("pt", st, const=True))),
        )
        self.assertEqual(
            "\n".join(["struct point_tag", "{", "  int const x;", "};"]),
            right_w.write_str(C.declaration_statement(st)),
        )

        td_const = C.typedef("const_u16_t", "uint16_t", const=True)
        self.assertEqual("typedef uint16_t const const_u16_t;", right_w.write_str(C.declaration_statement(td_const)))

    def test_type_wrapping_typedef_struct_union_and_enum(self) -> None:
        C = cfile.CFactory()
        right_w = self._east_writer(style.Alignment.RIGHT)
        west_w = cfile.Writer()

        pos_td = C.typedef("VehiclePosition_t", "struct VehiclePosition_tag")
        st = C.struct("apx_node_instance_tag")
        un = C.union("raw_tag")
        en = C.enum("state_tag")

        param = C.variable("val", C.type(pos_td, const=True), pointer=True)
        fn = C.function("Write_Pos", "apx_error_t", params=[param])
        self.assertEqual(
            "apx_error_t Write_Pos(VehiclePosition_t const *val);",
            right_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "apx_error_t Write_Pos(const VehiclePosition_t* val);",
            west_w.write_str(C.declaration_statement(fn)),
        )

        get_fn = C.function("GetNode", C.type(st, const=True, pointer=True))
        self.assertEqual(
            "struct apx_node_instance_tag const *GetNode(void);",
            right_w.write_str(C.declaration_statement(get_fn)),
        )
        self.assertEqual(
            "union raw_tag const *u;",
            right_w.write_str(C.declaration_statement(C.variable("u", C.type(un, const=True, pointer=True)))),
        )
        self.assertEqual(
            "enum state_tag const *e;",
            right_w.write_str(C.declaration_statement(C.variable("e", C.type(en, const=True, pointer=True)))),
        )

        # MultiDeclaration compatibility with wrapped TypeDef
        p1 = C.variable("p1", C.type(pos_td, const=True), pointer=True)
        p2 = C.variable("p2", C.type(pos_td, const=True), pointer=True)
        self.assertEqual(
            "VehiclePosition_t const *p1, *p2;",
            right_w.write_str(C.multi_declaration_statement(p1, p2)),
        )

        fp = C.function_pointer("cb", "void")
        with self.assertRaises(TypeError):
            C.type(fp)


class TestRestrictAndAtomicQualifiers(unittest.TestCase):

    def test_restrict_on_pointers_and_parameters(self) -> None:
        C = cfile.CFactory()
        left_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.LEFT))
        right_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        mid_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.MIDDLE))

        # memcpy-style function prototype with restrict pointer parameters
        fn = C.function("my_memcpy", C.type("void", pointer=True))
        fn.make_param("dst", "void", pointer=True, restrict=True)
        fn.make_param("src", C.type("void", const=True), pointer=True, restrict=True)
        fn.make_param("n", "size_t")
        self.assertEqual(
            "void* my_memcpy(void* restrict dst, const void* restrict src, size_t n);",
            left_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "void *my_memcpy(void *restrict dst, const void *restrict src, size_t n);",
            right_w.write_str(C.declaration_statement(fn)),
        )
        self.assertEqual(
            "void * my_memcpy(void * restrict dst, const void * restrict src, size_t n);",
            mid_w.write_str(C.declaration_statement(fn)),
        )

        # Combining const + restrict on pointer variable
        p_const_restrict = C.variable("p", "int", pointer=True, const=True, restrict=True)
        self.assertEqual("int* const restrict p;", left_w.write_str(C.declaration_statement(p_const_restrict)))
        self.assertEqual("int *const restrict p;", right_w.write_str(C.declaration_statement(p_const_restrict)))
        self.assertEqual("int * const restrict p;", mid_w.write_str(C.declaration_statement(p_const_restrict)))

        # restrict on Type itself (and variable using that Type)
        restrict_void_ptr = C.type("void", pointer=True, restrict=True)
        self.assertEqual("void* restrict", left_w.write_str(C.declaration(restrict_void_ptr)))
        self.assertEqual("void *restrict", right_w.write_str(C.declaration(restrict_void_ptr)))
        self.assertEqual("void * restrict", mid_w.write_str(C.declaration(restrict_void_ptr)))

        v_from_type = C.variable("buf", restrict_void_ptr)
        self.assertEqual("void* restrict buf;", left_w.write_str(C.declaration_statement(v_from_type)))
        self.assertEqual("void *restrict buf;", right_w.write_str(C.declaration_statement(v_from_type)))
        self.assertEqual("void * restrict buf;", mid_w.write_str(C.declaration_statement(v_from_type)))

        # restrict on Variable whose Type is already a pointer (and typedef pointer)
        v_ptr_type = C.variable("out", C.type("uint8_t", pointer=True), restrict=True)
        self.assertEqual("uint8_t* restrict out;", left_w.write_str(C.declaration_statement(v_ptr_type)))
        self.assertEqual("uint8_t *restrict out;", right_w.write_str(C.declaration_statement(v_ptr_type)))
        self.assertEqual("uint8_t * restrict out;", mid_w.write_str(C.declaration_statement(v_ptr_type)))

        byte_ptr_td = C.typedef("byte_ptr_t", "uint8_t", pointer=True)
        v_td_restrict = C.variable("ptr", byte_ptr_td, restrict=True)
        self.assertEqual("byte_ptr_t restrict ptr;", right_w.write_str(C.declaration_statement(v_td_restrict)))

        # typedef, struct member, and multi-declaration with restrict
        self.assertEqual(
            "typedef uint8_t *restrict rbuf_t;",
            right_w.write_str(C.typedef_statement("rbuf_t", "uint8_t", pointer=True, restrict=True)),
        )
        s = C.struct("span")
        s.make_member("data", "uint8_t", pointer=True, restrict=True)
        self.assertIn("uint8_t *restrict data;", right_w.write_str(C.declaration_statement(s)))

        a = C.variable("a", "int", pointer=True, restrict=True)
        b = C.variable("b", "int", pointer=True, restrict=True)
        self.assertEqual(
            "int *restrict a, *restrict b;",
            right_w.write_str(C.multi_declaration_statement(a, b)),
        )

        # Nested pointer Type with restrict
        nested_r = C.type(C.type("int", pointer=True, restrict=True), pointer=True)
        self.assertEqual("int* restrict*", left_w.write_str(C.declaration(nested_r)))
        self.assertEqual("int *restrict *", right_w.write_str(C.declaration(nested_r)))

        # restrict on non-pointer types must raise ValueError
        with self.assertRaises(ValueError):
            C.variable("bad", "int", restrict=True)
        with self.assertRaises(ValueError):
            C.type("int", restrict=True)
        with self.assertRaises(ValueError):
            C.struct_member("bad", "int", restrict=True)
        with self.assertRaises(ValueError):
            C.typedef("bad_t", "int", restrict=True)

    def test_atomic_qualifier_west_east_and_pointers(self) -> None:
        C = cfile.CFactory()
        west_w = cfile.Writer(cfile.StyleOptions(pointer_alignment=style.Alignment.RIGHT))
        east_w = cfile.Writer(
            cfile.StyleOptions(
                pointer_alignment=style.Alignment.RIGHT,
                type_qualifier_order=["type", "const", "volatile"],
            )
        )
        custom_east_w = cfile.Writer(
            cfile.StyleOptions(
                pointer_alignment=style.Alignment.RIGHT,
                type_qualifier_order=["type", "_Atomic", "const", "volatile"],
            )
        )

        cnt = C.variable("counter", "uint32_t", atomic=True)
        self.assertEqual("_Atomic uint32_t counter;", west_w.write_str(C.declaration_statement(cnt)))
        self.assertEqual("uint32_t _Atomic counter;", east_w.write_str(C.declaration_statement(cnt)))

        const_atomic = C.variable("flag", "bool", const=True, atomic=True)
        self.assertEqual("const _Atomic bool flag;", west_w.write_str(C.declaration_statement(const_atomic)))
        self.assertEqual("bool const _Atomic flag;", east_w.write_str(C.declaration_statement(const_atomic)))
        self.assertEqual("bool _Atomic const flag;", custom_east_w.write_str(C.declaration_statement(const_atomic)))

        # Atomic pointer vs pointer to atomic value
        atomic_ptr = C.variable("head", "node_t", pointer=True, atomic=True)
        ptr_to_atomic = C.variable("ref", C.type("uint32_t", atomic=True), pointer=True)
        self.assertEqual("node_t *_Atomic head;", west_w.write_str(C.declaration_statement(atomic_ptr)))
        self.assertEqual("_Atomic uint32_t *ref;", west_w.write_str(C.declaration_statement(ptr_to_atomic)))

        # Typedef and struct member with atomic
        self.assertEqual(
            "typedef _Atomic uint32_t atomic_u32_t;",
            west_w.write_str(C.typedef_statement("atomic_u32_t", "uint32_t", atomic=True)),
        )
        s = C.struct("state")
        s.make_member("seq", "uint32_t", atomic=True)
        self.assertIn("_Atomic uint32_t seq;", west_w.write_str(C.declaration_statement(s)))

        # MultiDeclaration rejects mismatched atomic base qualifier
        a1 = C.variable("a", "int", atomic=True)
        a2 = C.variable("b", "int")
        with self.assertRaises(ValueError):
            C.multi_declaration(a1, a2)

    def test_register_and_thread_local_storage_classes(self) -> None:
        C = cfile.CFactory()
        c99_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C99))
        c11_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C11))
        c23_w = cfile.Writer(cfile.StyleOptions(standard=cfile.CStd.C23))

        # register variable, parameter, and multi-declaration
        reg_i = C.variable("i", "int", register=True)
        reg_j = C.variable("j", "int", register=True)
        self.assertEqual("register int i = 0;", c99_w.write_str(C.declaration_statement(reg_i, 0)))
        self.assertEqual(
            "register int i = 0, j = 1;",
            c99_w.write_str(C.multi_declaration_statement((reg_i, 0), (reg_j, 1))),
        )
        fn = C.function("hot_loop", "void")
        fn.make_param("count", "size_t", register=True)
        self.assertEqual("void hot_loop(register size_t count);", c99_w.write_str(C.declaration_statement(fn)))

        # thread_local adapts to CStd (< C23 -> _Thread_local, >= C23 -> thread_local)
        tls = C.variable("last_err", "int", thread_local=True)
        static_tls = C.variable("tls_buf", "uint8_t", static=True, array=16, thread_local=True)
        extern_tls = C.variable("shared_ctx", "ctx_t", pointer=True, extern=True, thread_local=True)

        self.assertEqual("_Thread_local int last_err = 0;", c99_w.write_str(C.declaration_statement(tls, 0)))
        self.assertEqual("_Thread_local int last_err = 0;", c11_w.write_str(C.declaration_statement(tls, 0)))
        self.assertEqual("thread_local int last_err = 0;", c23_w.write_str(C.declaration_statement(tls, 0)))

        self.assertEqual(
            "static _Thread_local uint8_t tls_buf[16];",
            c11_w.write_str(C.declaration_statement(static_tls)),
        )
        self.assertEqual(
            "static thread_local uint8_t tls_buf[16];",
            c23_w.write_str(C.declaration_statement(static_tls)),
        )
        self.assertEqual(
            "extern _Thread_local ctx_t* shared_ctx;",
            c11_w.write_str(C.declaration_statement(extern_tls)),
        )
        self.assertEqual(
            "extern thread_local ctx_t* shared_ctx;",
            c23_w.write_str(C.declaration_statement(extern_tls)),
        )

        # Invalid storage class combinations
        with self.assertRaises(ValueError):
            C.variable("bad1", "int", static=True, extern=True)
        with self.assertRaises(ValueError):
            C.variable("bad2", "int", static=True, register=True)
        with self.assertRaises(ValueError):
            C.variable("bad3", "int", extern=True, register=True)
        with self.assertRaises(ValueError):
            C.variable("bad4", "int", register=True, thread_local=True)
        with self.assertRaises(ValueError):
            C.multi_declaration(tls, C.variable("plain", "int"))


if __name__ == '__main__':
    unittest.main()
