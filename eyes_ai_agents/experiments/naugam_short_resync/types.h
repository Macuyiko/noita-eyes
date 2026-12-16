#include <stdint.h>
typedef struct{uint32_t code;int kind;uint8_t lh[4],rh[4],lr[4],rr[4];} Witness;
typedef struct{uint64_t words,classes,pairs;uint32_t maxclass,witnesses,patterns[3];uint64_t elapsed;int status;} Stats;
