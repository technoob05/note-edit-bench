#define TSF_IMPLEMENTATION
#include "tsf.h"
#include <stdio.h>
int main(int c, char** v) {
  tsf* f = tsf_load_filename(v[1]);
  int sr = atoi(v[2]);
  if (!f) return 2;
  int bank, prog, key;
  float vel, dur, tail;
  char out[512];
  while (scanf("%d %d %d %f %f %f %511s", &bank, &prog, &key, &vel, &dur, &tail, out) == 7) {
    tsf_reset(f);
    tsf_set_output(f, TSF_MONO, sr, -6);
    int p = tsf_get_presetindex(f, bank, prog);
    if (p < 0) return 3;
    int a = (int)(dur * sr), b = (int)(tail * sr);
    float* buf = calloc(a + b, 4);
    tsf_note_on(f, p, key, vel);
    tsf_render_float(f, buf, a, 0);
    tsf_note_off(f, p, key);
    tsf_render_float(f, buf + a, b, 0);
    FILE* o = fopen(out, "wb");
    fwrite(buf, 4, a + b, o);
    fclose(o);
    free(buf);
  }
  return 0;
}
