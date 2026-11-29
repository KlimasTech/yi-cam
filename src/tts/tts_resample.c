/* tts_resample: WAV (16-bit mono, dowolna częstotliwość z nagłówka) ze stdin -> surowe PCM s16le 16 kHz na stdout. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

int main(void) {
    unsigned char h[44];
    if (fread(h, 1, 44, stdin) != 44 || memcmp(h, "RIFF", 4) || memcmp(h + 8, "WAVE", 4)) return 1;
    uint32_t sr = h[24] | h[25] << 8 | h[26] << 16 | (uint32_t)h[27] << 24;
    if (sr == 0) return 1;
    size_t cap = 1 << 20, n = 0;
    int16_t *in = malloc(cap * sizeof(int16_t));
    if (!in) return 1;
    for (;;) {
        if (n == cap) { cap *= 2; in = realloc(in, cap * sizeof(int16_t)); if (!in) return 1; }
        size_t r = fread(in + n, sizeof(int16_t), cap - n, stdin);
        if (r == 0) break;
        n += r;
    }
    if (n < 2) return 1;
    size_t out = (size_t)((double)n * 16000.0 / sr);
    for (size_t i = 0; i < out; i++) {
        double pos = (double)i * sr / 16000.0;
        size_t k = (size_t)pos;
        double f = pos - k;
        int16_t a = in[k], b = in[k + 1 < n ? k + 1 : k];
        int16_t o = (int16_t)(a + (b - a) * f);
        fwrite(&o, 2, 1, stdout);
    }
    return 0;
}
