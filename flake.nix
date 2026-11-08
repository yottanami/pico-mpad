{
  description = "Dev tooling for flashing and uploading the pico-mpad CircuitPython macropad";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      # Tools you need to put software on the Pico:
      #   circup   - installs/updates CircuitPython libraries (adafruit_hid) onto the
      #              CIRCUITPY drive, fetching the correct bundle automatically. This
      #              replaces the README's "download the bundle, unzip, copy adafruit_hid"
      #              steps.
      #   picotool - inspect the Pico and reboot it into BOOTSEL for flashing firmware.
      #   python3  - circup's runtime, also handy for a REPL over the serial console.
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = [
            pkgs.circup
            pkgs.picotool
            pkgs.python3
          ];
          shellHook = ''
            echo "pico-mpad dev shell"
            echo "  1. Flash CircuitPython UF2 (only once): hold BOOTSEL, plug in,"
            echo "     drop the UF2 onto the RPI-RP2 drive (or: picotool load firmware.uf2)."
            echo "  2. Upload everything:  nix run .#upload"
            echo "     (installs adafruit_hid via circup, then copies src/*.py)"
          '';
        };
      });

      # `nix run .#upload` : install the HID library and copy the macropad code
      # onto the mounted CIRCUITPY drive. Works from a plain `nix run` without
      # needing the dev shell.
      apps = forAllSystems (pkgs:
        let
          upload = pkgs.writeShellApplication {
            name = "pico-mpad-upload";
            runtimeInputs = [ pkgs.circup pkgs.util-linux pkgs.coreutils ];
            text = ''
              set -euo pipefail
              here="''${1:-}"
              # Locate the CIRCUITPY drive (allow override as $1).
              if [ -n "$here" ]; then
                dest="$here"
              else
                dest="$(lsblk -o LABEL,MOUNTPOINT -nr | awk '$1=="CIRCUITPY"{print $2; exit}')"
              fi
              if [ -z "''${dest:-}" ] || [ ! -d "$dest" ]; then
                echo "error: CIRCUITPY drive not found/mounted." >&2
                echo "  - Make sure CircuitPython is installed and the Pico is plugged in." >&2
                echo "  - If it is plugged in but not mounted, mount it (e.g. 'udisksctl mount -b /dev/sdX1')" >&2
                echo "  - Or pass the mount path explicitly: nix run .#upload -- /run/media/you/CIRCUITPY" >&2
                exit 1
              fi
              echo "==> CIRCUITPY at: $dest"
              echo "==> installing adafruit_hid library via circup"
              circup --path "$dest" install adafruit_hid
              echo "==> copying macropad code"
              # `nix run` keeps the caller's CWD, so run this from the repo root.
              if [ ! -f ./src/code.py ]; then
                echo "error: run this from the pico-mpad repo root (no ./src/code.py here)." >&2
                exit 1
              fi
              cp -v ./src/code.py ./src/key_mapping.py "$dest"/
              sync
              echo "==> done. Eject with: udisksctl unmount -b <device>  (or your DE's eject)"
            '';
          };
        in
        {
          upload = { type = "app"; program = "${upload}/bin/pico-mpad-upload"; };
          default = self.apps.${pkgs.stdenv.hostPlatform.system}.upload;
        });
    };
}
