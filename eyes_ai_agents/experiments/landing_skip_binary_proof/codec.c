#include <ctype.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int encode(FILE *ascii, FILE *binary) {
    char row[65536];
    uint64_t count = 0, deletions = 0, literals = 0;
    int empty = 0;
    while (fgets(row, sizeof(row), ascii)) {
        char *cursor = row;
        while (isspace((unsigned char)*cursor))
            ++cursor;
        int remove = *cursor == 'd';
        if (remove)
            ++cursor;
        ++count;
        deletions += remove;
        empty = 0;
        if (fputc(remove ? 'd' : 'a', binary) == EOF)
            return 1;
        unsigned width = 0;
        while (1) {
            char *end;
            long literal = strtol(cursor, &end, 10);
            if (cursor == end || literal < -2147483647L || literal > 2147483647L)
                return 1;
            cursor = end;
            uint32_t stored = literal < 0 ? ((uint32_t)-literal << 1) | 1 : (uint32_t)literal << 1;
            do {
                int byte = stored & 127;
                stored >>= 7;
                if (fputc(byte | (stored ? 128 : 0), binary) == EOF)
                    return 1;
            } while (stored);
            if (!literal)
                break;
            ++width;
            ++literals;
        }
        while (isspace((unsigned char)*cursor))
            ++cursor;
        if (*cursor)
            return 1;
        empty = !remove && width == 0;
    }
    if (!empty || ferror(ascii) || ferror(binary))
        return 1;
    printf("records %llu deletions %llu literals %llu\n",
        (unsigned long long)count, (unsigned long long)deletions, (unsigned long long)literals);
    return 0;
}

static int check(FILE *ascii, FILE *binary) {
    uint64_t count = 0, deletions = 0, literals = 0;
    int kind, last_empty = 0;
    while ((kind = fgetc(binary)) != EOF) {
        int first;
        do {
            first = fgetc(ascii);
        } while (first != EOF && isspace(first));
        if (first == EOF || (kind != 'a' && kind != 'd') || ((kind == 'd') != (first == 'd')))
            return 1;
        if (kind == 'a' && ungetc(first, ascii) == EOF)
            return 1;
        ++count;
        deletions += kind == 'd';
        unsigned width = 0;
        while (1) {
            uint32_t encoded = 0;
            int byte, shift = 0;
            do {
                byte = fgetc(binary);
                if (byte == EOF || shift > 28 || (shift == 28 && (byte & 127) > 15))
                    return 1;
                encoded |= (uint32_t)(byte & 127) << shift;
                shift += 7;
            } while (byte & 128);
            int original;
            if (fscanf(ascii, "%d", &original) != 1)
                return 1;
            int destination = (int)(encoded >> 1);
            if (encoded & 1)
                destination = -destination;
            if (destination != original)
                return 1;
            if (!destination)
                break;
            ++width;
            ++literals;
        }
        last_empty = kind == 'a' && width == 0;
    }
    int trailing;
    do {
        trailing = fgetc(ascii);
    } while (trailing != EOF && isspace(trailing));
    if (trailing != EOF || !last_empty || ferror(ascii) || ferror(binary))
        return 1;
    printf("records %llu deletions %llu literals %llu\n",
        (unsigned long long)count, (unsigned long long)deletions, (unsigned long long)literals);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 4 || (strcmp(argv[1], "encode") && strcmp(argv[1], "check")))
        return 2;
    int validating = strcmp(argv[1], "check") == 0;
    FILE *ascii = fopen(argv[2], "rb");
    FILE *binary = fopen(argv[3], validating ? "rb" : "wb");
    if (!ascii || !binary)
        return 2;
    static char input_buffer[1 << 20], output_buffer[1 << 20];
    setvbuf(ascii, input_buffer, _IOFBF, sizeof(input_buffer));
    setvbuf(binary, output_buffer, _IOFBF, sizeof(output_buffer));
    int result = validating ? check(ascii, binary) : encode(ascii, binary);
    if (fclose(binary))
        result = 1;
    fclose(ascii);
    return result;
}
