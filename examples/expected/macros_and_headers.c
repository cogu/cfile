#ifndef API_HEADER_H
#define API_HEADER_H

#include <stdint.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

#define BIT_MASK(bit) (1U << (bit))
#define SET_FLAG(reg, bit, en) \
    ((reg) = ((en) ? \
        ((reg) | BIT_MASK(bit)) : \
        ((reg) & ~BIT_MASK(bit))))
#define SAFE_FREE(ptr) \
    do { \
        free(ptr); \
        (ptr) = NULL; \
    } while (0)

void api_init(void);

#ifdef __cplusplus
}
#endif // extern "C"

#endif // API_HEADER_H
