#!/usr/bin/env bash
# Prints raw version output of every gamedev tool. GUI apps run under xvfb-run so nothing needs a display.
export PATH=/workspace/gamedev/bin:$PATH
X="xvfb-run -a"
run(){ echo "=== $*"; timeout 40 "$@" 2>&1 | grep -vE 'Fontconfig error|QGLXContext|^/lib/|type2-runtime|Carla does not|Jack appears|Use `codium --trace' ; }
run godot --version
run godot43 --version
echo "=== blender --version"; timeout 40 blender --version 2>&1 | head -3 #
run $X krita --version
run pixelorama --version
run $X gimp --version
run $X audacity --version
run lmms --version
run $X tiled --version
run codium --version
run codium --list-extensions --show-versions
run twine --version
run git --version
run git lfs version
run gh --version
run node -v
run npm -v
run gamedev-python --version
run gamedev-python -c "import pygame, pytest; print('pygame-ce', pygame.version.ver, '| pytest', pytest.__version__)"
run choicescript --version
run butler -V
