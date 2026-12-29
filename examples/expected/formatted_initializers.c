typedef struct {
  const char *name; // Device name
  uint8_t retries; // Max retry count
  uint8_t key[6];
  uint8_t scratch[4];
} device_cfg_t;

static const device_cfg_t default_cfg = {
  .name = "sensor-1",
  .retries = 3, // Default policy
  .key = {
    0x10u, 0x20u, 0x30u, 0x40u,
    0x50u, 0x60u,
  },
  .scratch = { 0 },
};
