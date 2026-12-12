typedef int (*read_fn_t)(uint8_t* data);

struct driver_ops_t {
    int (*read)(uint8_t* buf);
    void (* const reset)(void);
};

static inline uint16_t read_u16(const uint8_t* buf) {
    return ((uint16_t)buf[0] << 8U) | buf[1];
}

int log_msg(const char* fmt, ...);
