/* === CStd.C11 === */
typedef struct __attribute__((packed)) {
    uint8_t tag;
    uint32_t value;
} pkt_t;
_Static_assert(sizeof(pkt_t) == 5, "");

static _Thread_local pkt_t rx_pkt = {0};

__attribute__((warn_unused_result)) int pkt_init(__attribute__((unused)) void* ctx);
__attribute__((deprecated("use pkt_init"))) void pkt_reset_old(void);

/* === CStd.C23 === */
typedef struct __attribute__((packed)) {
    uint8_t tag;
    uint32_t value;
} pkt_t;
static_assert(sizeof(pkt_t) == 5);

static thread_local pkt_t rx_pkt = {};

[[nodiscard("check status")]] int pkt_init([[maybe_unused]] void* ctx);
[[deprecated("use pkt_init")]] void pkt_reset_old(void);
