{
  description = "HT-AIMC, designed in Schemify";

  # The local Schemify checkout. Nix locks commits, not a dirty tree: `agent-snapshot` is the branch
  # that commits the working tree. Move to `ref=main` once that work is committed there, then
  # `nix flake update schemify`.
  inputs.schemify.url = "git+file:///home/omare/Documents/Projects/EDA-Tools/Schematic/Schemify-zig?ref=agent-snapshot&submodules=1";
  # VerA: `aimc/run_all.sh` needs v0.23 or later.
  inputs.vera.url = "git+file:///home/omare/Documents/Projects/EDA-Tools/Simulator/VerA?ref=refs/tags/v0.23.0";

  # `nix develop` has the layout tools and simulators; `nix run . -- edit .` opens the editor on this
  # project with them on its PATH. PDKs and plugins come from Schemify's own store.
  outputs =
    { schemify, vera, ... }:
    let
      system = "x86_64-linux";
      pkgs = schemify.inputs.nixpkgs.legacyPackages.${system};
      sprack = schemify.inputs.sprack;

      # ASAP7 for KLayout and LayoutRack (ASAP7_ROOT): OpenROAD's platform files. This commit has the
      # V5.M6/V7.M8.AUX.2 fix of 2026-11-06 and is the last with `asap7.lydrc`; the next one replaces
      # the deck with a Python script that LayoutRack cannot read. DRC only: no open LVS deck for
      # KLayout, and no Magic tech file.
      asap7 =
        pkgs.fetchFromGitHub {
          owner = "The-OpenROAD-Project";
          repo = "OpenROAD-flow-scripts";
          rev = "92833249ee88";
          sparseCheckout = [
            "flow/platforms/asap7/drc"
            "flow/platforms/asap7/lef"
            "flow/platforms/asap7/KLayout"
          ];
          hash = "sha256-NLdHBcuDWio7H7iReTJfNAQPr+ZNDqP9TawgspfQhQo=";
        }
        + "/flow/platforms/asap7";

      # SKY130 (Magic, Netgen, KLayout and ngspice files, primitive devices): open_pdks as ciel
      # publishes it. PDK_ROOT for the tools; the project's own `set PDK_ROOT` still wins in Schemify.
      ciel = "https://github.com/fossi-foundation/ciel-releases/releases/download/sky130-8afc8346a57fe1ab7934ba5a6056ea8b43078e71";
      sky130 = pkgs.runCommand "sky130A" { nativeBuildInputs = [ pkgs.zstd ]; } ''
        mkdir x
        for f in ${common} ${primitives} ${stdcells}; do tar --zstd -xf $f -C x; done
        mkdir $out && cp -r x/sky130A $out/
      '';
      common = pkgs.fetchurl {
        url = "${ciel}/common.tar.zst";
        hash = "sha256-vopUg0H9kXevnkYa17T92Jr74D26aNxC0VUyH9w/hr8=";
      };
      primitives = pkgs.fetchurl {
        url = "${ciel}/sky130_fd_pr.tar.zst";
        hash = "sha256-DOTQNwGnUO4NaX0DU2yy4+yJyMf0yjfRp3NtVGh0+uY=";
      };

      stdcells = pkgs.fetchurl {
        url = "${ciel}/sky130_fd_sc_hd.tar.zst";
        hash = "sha256-FwR1Bc//MIQb9TlguMv558ebKju7Lr7AuyVOtEHkzh4=";
      };

      # Schemify's builtin Python libraries, from the same pinned snapshot, laid out as importable
      # packages (gmidw, sprack and cktimg keep the package itself in python/).
      zig = schemify.inputs.zig-overlay.packages.${system}."master-2026-11-14";
      aimcPython = pkgs.stdenvNoCC.mkDerivation {
        name = "schemify-python";
        dontUnpack = true;
        dontFixup = true;
        nativeBuildInputs = [ zig pkgs.python3 ];
        buildPhase = ''
          export HOME=$TMPDIR ZIG_GLOBAL_CACHE_DIR=$TMPDIR/zgc
          mkdir -p $out
          for d in sprack secular; do
            cp -r ${schemify}/builtin/$d $d && chmod -R u+w $d
            (cd $d && zig build py -Doptimize=ReleaseSafe -Dtarget=x86_64-linux-gnu.2.28)
          done
          cp -r sprack/python $out/sprack
          cp -r ${schemify}/builtin/gmidw/python $out/gmidw
          cp -r ${schemify}/builtin/cktimg/python $out/cktimg
          cp -r secular/python/rla $out/rla
        '';
        dontInstall = true;
      };

      tools = [
        # Layout: draw and DRC; Magic and Netgen for SKY130's LVS and RC extraction.
        pkgs.klayout
        pkgs.magic-vlsi
        pkgs.netgen-vlsi # `pkgs.netgen` is a mesh generator
        # Simulation: Verilog-A through VACASK's own openvaf-r (OSDI, for ngspice too) or VerA.
        pkgs.ngspice
        sprack.packages.${system}.vacask
        vera.packages.${system}.default
        # The AIMC flow: studies, sizing scripts, the digital baseline.
        (pkgs.python3.withPackages (p: [ p.numpy p.scipy p.matplotlib p.klayout ]))
        pkgs.yosys
        pkgs.iverilog
      ];

      # ponytail: Schemify's zigDeps hash is stale at this commit. Once its flake.nix has the new one,
      # replace `src` and `fixed` with `schemify` itself.
      src = pkgs.runCommand "schemify-src" { } ''
        cp -r ${schemify} $out && chmod -R u+w $out
        sed -i 's|sha256-u2MP5gT1F0jD+hYR3LbAnucJtPwtW2vtzX+mebXVa8U=|sha256-xWSfcJ/zlNs3O+RDUbumcQVRL8RxptJzZ7kVMfv+vBQ=|' $out/flake.nix
      '';
      fixed = (import "${src}/flake.nix").outputs (schemify.inputs // { self = fixed // { outPath = "${src}"; }; });

      # The app with the tools: the store's own installs still come first on its PATH.
      withTools =
        name: app:
        pkgs.writeShellScriptBin name ''
          export PATH="$PATH:${pkgs.lib.makeBinPath tools}" ASAP7_ROOT="''${ASAP7_ROOT:-${asap7}}" PDK_ROOT="''${PDK_ROOT:-${sky130}}"
          exec ${app}/bin/schemify "$@"
        '';
      apps = fixed.packages.${system};
    in
    {
      packages.${system} = {
        default = withTools "schemify" apps.default;
        schemify = withTools "schemify" apps.schemify;
        schemify-dev = withTools "schemify-dev" apps.schemify-dev;
      };
      devShells.${system}.default = pkgs.mkShell {
        packages = tools;
        ASAP7_ROOT = asap7;
        PDK_ROOT = sky130;
        PYTHONPATH = aimcPython;
        PYTHONDONTWRITEBYTECODE = "1";
      };
    };
}
