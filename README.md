<!-- Generated from private documentation source. Do not edit directly. Source SHA256: 18d3412a97d8225c78a2a65071fc7a61d02bee6cf4a2e832e20f8b65c8651997 -->

# gdam Godot fixture

This empty Godot project is a consumer fixture for add-on tooling.

## Contributor checks

```sh
mise run setup
mise run build
mise run test
```

Setup installs the locked Godot editor and checks its version. Build checks the authored project and icon. The unit test imports a disposable copy with that editor and verifies the imported icon. `mise run check` runs all three stages. `mise run clean` removes generated import files and logs.
