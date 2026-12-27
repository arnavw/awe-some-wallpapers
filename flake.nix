{
  description = "awe-some-wallpapers: tools to check and test the scripts";

  # Inside the monorepo the root flake evaluates this file with its own nixpkgs,
  # so this input is only used when the folder stands alone.
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "aarch64-darwin"
        "x86_64-darwin"
        "aarch64-linux"
        "x86_64-linux"
      ];
    in
    {
      devShells = nixpkgs.lib.genAttrs systems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShellNoCC {
            packages = [
              pkgs.just
              pkgs.python3
              pkgs.ruff
              pkgs.shellcheck
              pkgs.stdenv.cc # builds helper.c
            ];
          };
        }
      );
    };
}
