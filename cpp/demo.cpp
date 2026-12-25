#include "BasicPitchEvidence.h"
#include <cstdio>
#include <fstream>
#include <string>
using namespace polyphonic;
int main(int c, char** v) {
  std::ifstream f(v[2], std::ios::binary | std::ios::ate);
  std::vector<float> x(f.tellg() / 4);
  f.seekg(0);
  f.read((char*)x.data(), x.size() * 4);
  BasicPitchEvidence bp;
  if (!bp.load(v[1])) return 9;
  auto ev = bp.compute(x.data(), (int)x.size(), 44100);
  auto a = analyze(x.data(), (int)x.size(), Params::forSampleRate(44100), &ev);
  std::map<int, NoteEdit> ed;
  if (c > 4) {
    for (int i = 4; i + 1 < c; i += 2) ed[std::atoi(v[i])].semitones = std::atof(v[i + 1]);
  } else {
    for (size_t i = 0; i < a.notes.size(); ++i)
      if (a.notes[i].active)
        std::printf("%zu %.3f %.3f %.2f %.4g %.2f\n", i, a.frameToSeconds(a.notes[i].startFrame), a.frameToSeconds(a.notes[i].endFrame), a.notes[i].medianMidi(), a.notes[i].energy, a.notes[i].probability);
  }
  auto y = render(a, {x}, ed);
  std::ofstream(v[3], std::ios::binary).write((char*)y[0].data(), y[0].size() * 4);
}
