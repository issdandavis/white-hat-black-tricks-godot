#!/usr/bin/env bash
# Gamedev center restore script. Safe to re-run (idempotent).
# Restores: PATH, apt runtime packages, desktop launchers, git-lfs, Twine library link, Node LTS fallback.
# Usage: /workspace/gamedev/setup.sh        (add --no-apt to skip package installs)
set -euo pipefail
GD=/workspace/gamedev
log(){ printf '\033[1;34m[gamedev]\033[0m %s\n' "$*"; }

# 1) PATH in ~/.bashrc and ~/.profile
LINE='case ":$PATH:" in *":/workspace/gamedev/bin:"*) ;; *) export PATH="/workspace/gamedev/bin:$PATH";; esac  # gamedev-center'
for rc in "$HOME/.bashrc" "$HOME/.profile"; do
  touch "$rc"
  grep -q '# gamedev-center' "$rc" || { echo "$LINE" >> "$rc"; log "PATH added to $rc"; }
done
export PATH="$GD/bin:$PATH"

# 2) apt packages (runtime libs for extracted AppImages / Electron / Godot, plus git tooling)
PKGS=(git git-lfs gh xz-utils unzip zstd curl ca-certificates xvfb xauth
      libfuse2t64 libgl1 libegl1 libgles2 libglu1-mesa libopengl0 libvulkan1 mesa-vulkan-drivers
      libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0
      libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 libxcb-xkb1 libxi6 libxrandr2 libxinerama1 libxcursor1
      libnss3 libatk-bridge2.0-0t64 libgtk-3-0t64 libgbm1 libasound2t64 libsecret-1-0 libdrm2
      libpulse0 libjack-jackd2-0 libfontconfig1 fontconfig fonts-dejavu-core desktop-file-utils)
if [ "${1:-}" != "--no-apt" ]; then
  SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
  missing=()
  for p in "${PKGS[@]}"; do
    [ "$p" = gh ] && command -v gh >/dev/null && continue   # gh may be a non-apt install in /usr/local/bin
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || missing+=("$p")
  done
  if [ ${#missing[@]} -gt 0 ]; then
    log "apt installing: ${missing[*]}"
    $SUDO apt-get update -qq
    # install individually-tolerant: skip names unavailable on this distro
    avail=(); for p in "${missing[@]}"; do apt-cache show "$p" >/dev/null 2>&1 && avail+=("$p") || log "skip unavailable pkg: $p"; done
    [ ${#avail[@]} -gt 0 ] && $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "${avail[@]}" >/dev/null
  else
    log "apt packages already present"
  fi
fi

# 3) git lfs
command -v git-lfs >/dev/null && git lfs install --skip-repo >/dev/null && log "git lfs installed (global hooks)"

# 4) Node LTS fallback (system node is used if present and LTS-major >= 20)
if ! command -v node >/dev/null || [ "$(node -v | sed 's/v\([0-9]*\).*/\1/')" -lt 20 ]; then
  if [ ! -x "$GD/tools/node/bin/node" ]; then
    NODE_VER=$(curl -fsSL https://nodejs.org/dist/index.json | python3 -c 'import json,sys;print([r for r in json.load(sys.stdin) if r["lts"]][0]["version"])' 2>/dev/null || echo v24.22.1)
    log "installing portable Node $NODE_VER"
    mkdir -p "$GD/tools/node"
    curl -fsSL "https://nodejs.org/dist/$NODE_VER/node-$NODE_VER-linux-x64.tar.xz" | tar -xJ --strip-components=1 -C "$GD/tools/node"
  fi
  for b in node npm npx; do ln -sfn "$GD/tools/node/bin/$b" "$GD/bin/$b"; done
fi

# 5) desktop launchers
APPS="$HOME/.local/share/applications"; mkdir -p "$APPS"
for f in "$GD"/docs/desktop/*.desktop; do
  install -m 0755 "$f" "$APPS/"
  [ -d "$HOME/Desktop" ] && install -m 0755 "$f" "$HOME/Desktop/"
done
command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" 2>/dev/null || true
log "desktop launchers installed to $APPS$([ -d "$HOME/Desktop" ] && echo " and ~/Desktop")"

# 6) Twine story library lives in the gamedev tree
mkdir -p "$GD/projects/twine-library"
[ -e "$HOME/Twine" ] || ln -s "$GD/projects/twine-library" "$HOME/Twine"

# 7) sanity: wrappers executable, self-contained Godot marker present
chmod +x "$GD"/bin/* 2>/dev/null || true
touch "$GD/tools/godot/._sc_" "$GD/tools/godot43/._sc_" "$GD/tools/pixelorama/Pixelorama-Linux-64bit/._sc_"
# 8) versioned Godot names on the system PATH (godot4.3 = Spiral Forge, godot4/godot4.7 = latest)
if command -v sudo >/dev/null && sudo -n true 2>/dev/null; then
  for n in godot4.3:godot43 godot4.7:godot godot4:godot; do sudo ln -sfn "$GD/bin/${n#*:}" "/usr/local/bin/${n%:*}"; done
fi
log "done. Open a new shell or run: export PATH=/workspace/gamedev/bin:\$PATH"
log "verify: /workspace/gamedev/docs/verify.sh"
