typedef uint8_t matrix_t[4][8];
extern const uint8_t lookup_table[];
char label[MAX_LABEL_LEN];

const uint8_t** buf_out;
uint32_t* const volatile hw_reg;

struct packet_t {
    uint32_t enabled : 1;
    uint32_t priority : 3;
    uint32_t length : 12;
    uint8_t payload[];
};
