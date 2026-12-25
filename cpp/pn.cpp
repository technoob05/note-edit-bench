#include "BasicPitchEvidence.h"
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
using namespace polyphonic;
static std::vector<float> load(const std::string& p) {
  std::ifstream f(p, std::ios::binary | std::ios::ate);
  std::vector<float> x(f.tellg() / 4);
  f.seekg(0);
  f.read((char*)x.data(), x.size() * 4);
  return x;
}
int main(int argc, char** argv) {
  BasicPitchEvidence bp;
  if (argc < 2 || !bp.load(argv[1])) return 9;
  std::string line;
  int target, n;
  double sr;
  std::string in, mode, om, ou;
  while (std::cin >> in >> sr >> mode >> target >> n >> om >> ou) {
    std::vector<double> s(n), e(n), k(n);
    for (int i = 0; i < n; ++i) std::cin >> s[i] >> e[i] >> k[i];
    auto x = load(in);
    Params p = Params::forSampleRate(sr);
    Analysis a;
    int hit = -1;
    if (mode == "score") {
      std::vector<Note> notes;
      for (int i = 0; i < n; ++i) {
        Note q;
        q.id = i;
        q.startFrame = std::max(0, (int)std::lround(s[i] * sr / p.hop));
        q.endFrame = std::max(q.startFrame + 1, std::min((int)(x.size() / p.hop), (int)std::lround(e[i] * sr / p.hop)));
        q.f0.assign(q.numFrames(), (float)(440.0 * std::pow(2.0, (k[i] - 69) / 12)));
        notes.push_back(q);
      }
      a = restore(x.data(), (int)x.size(), p, notes);
    } else {
      NoteEvidence ev = bp.compute(x.data(), (int)x.size(), sr);
      if (ev.empty()) return 8;
      if (mode == "guided") p.detectionMode = DetectionMode::NeuralGuided;
      a = analyze(x.data(), (int)x.size(), p, &ev);
    }
    double best = 0;
    for (size_t i = 0; i < a.notes.size(); ++i) {
      if (!a.notes[i].active || std::abs(a.notes[i].medianMidi() - k[target]) > 0.5) continue;
      double b = a.frameToSeconds(a.notes[i].startFrame), c = a.frameToSeconds(a.notes[i].endFrame);
      double o = std::min(c, e[target]) - std::max(b, s[target]);
      if (o > best) best = o, hit = (int)i;
    }
    int active = 0;
    for (auto& q : a.notes) active += q.active;
    std::printf("%s %s hit=%d overlap=%.3f active=%d\n", in.c_str(), mode.c_str(), hit >= 0, best, active);
    std::fflush(stdout);
    for (int z = 0; z < 2; ++z) {
      std::map<int, NoteEdit> ed;
      if (hit >= 0) {
        NoteEdit q;
        if (z) q.semitones = 2; else q.mute = true;
        ed[hit] = q;
      }
      auto y = render(a, {x}, ed);
      std::ofstream((z ? ou : om), std::ios::binary).write((char*)y[0].data(), y[0].size() * 4);
    }
  }
}
