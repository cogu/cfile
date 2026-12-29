void *copy_bytes(void *restrict dst, const void *restrict src, size_t len);

_Atomic uint32_t packet_count = 0;
static _Thread_local int last_err = 0;
register size_t idx = 0;

_Static_assert(sizeof(uint32_t) == 4, "uint32_t must be 4 bytes");
