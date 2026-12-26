#!/bin/sh
set -eu
cd "$(dirname "$0")"
V=1.22.0
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) ORT=onnxruntime-osx-arm64-$V ;;
  Linux-x86_64) ORT=onnxruntime-linux-x64-$V ;;
  *) echo "set up onnxruntime $V for $(uname -sm) by hand"; exit 1 ;;
esac
get() { [ -f "$2" ] || curl -fsSL "$1" -o "$2"; }
get https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2 ../GeneralUser.sf2
get https://github.com/SessionLoops/PitchNet/releases/download/models/basic_pitch_nmp.onnx basic_pitch_nmp.onnx
[ -d "$ORT" ] || curl -fsSL "https://github.com/microsoft/onnxruntime/releases/download/v$V/$ORT.tgz" | tar xz
if [ ! -d PitchNet ]; then
  git init -q PitchNet
  git -C PitchNet fetch -q --depth 1 https://github.com/SessionLoops/PitchNet 7207d6c222aac8a06e90e53ef291355f2d2ce3d3
  git -C PitchNet checkout -q FETCH_HEAD
fi
echo "2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec  basic_pitch_nmp.onnx
9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe  ../GeneralUser.sf2" | shasum -a 256 -c -
P=PitchNet/Source/Audio/Polyphonic
${CC:-cc} -O2 -o synth synth.c -lm
for t in pn demo; do
  ${CXX:-c++} -std=c++20 -O2 -DHAVE_ONNXRUNTIME=1 -I$P -I$ORT/include -o $t $t.cpp $P/*.cpp -L$ORT/lib -lonnxruntime -Wl,-rpath,"$PWD/$ORT/lib"
done
echo built
