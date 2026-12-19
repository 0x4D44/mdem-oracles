# HP 712 Color Recovery, HP-UX 9.07 VUE

HP-UX 9.07 running VUE on the emulated HP 9000/712 (Artist graphics), with HP's PEX
verification demo ("Welcome to PEXlib") drawn through Color Recovery. Captured by mdem
commit `034e967ef1b40b37106ee4228819ea6598bbfb87` (trunk, 2026-12-19), test
`hpux_9_07_vue_session_on_graphics_console` in `crates/mdhp-712/tests/hpux_9_07_install.rs`
(dev-fast build, guest second 548.5). That run's Color Recovery check passed: 65,536
recovered pixels matched the model exactly, 604 colours. The frames are emulator output,
not photographs of hardware.

| File | Size | SHA-256 |
|---|---|---|
| `hpux907-vue-color-recovery.png` | 1024x768, the whole screen | `08fa7dfadfcd96c0d65a8047e4bd5c120cf97cb78b0690b32d0fef1c677cd736` |
| `hpux907-vue-color-recovery-pex-2x.png` | 556x596, the PEX window at 2x (pixel doubling) | `099da9d127cdfa7ccd3364ec55ca6d326c4717a397ce25a1b2da833621311f4c` |

The whole-screen PNG holds exactly the pixels of the test's saved frame
`hpux907-gc-vue-color-recovery.ppm` (SHA-256
`c338790042b0ae7e9b67aae03e7713d92af44f15d28c699245b47a7698daf33d`). The crop is that
frame's columns 128-405 and rows 128-425, each pixel doubled.

These images show third-party software (HP-UX, VUE, PEXlib). They are not covered by
this repository's MIT licence.
