# OnePlus 10 Pro GKI 5.10.226

Experimental ARM64 kernel port for the OnePlus 10 Pro NE2213 on OxygenOS
NE2213_15.0.0.1302(EX01), Android 15. This repository publishes the port
configuration and small source patch. The kernel source comes from OnePlusOSS.

## Test status

| Feature | Result |
| --- | --- |
| Boot from the active slot | Android completed boot after a normal reboot. The running release and embedded config matched the build. |
| Android Wi-Fi, camera, USB and Kali chroot | Stock Wi-Fi connected, camera preview opened, ADB worked over USB, and Kali chroot ran a test command. |
| Internal Qualcomm Wi-Fi | Passive monitor receive confirmed using the RX counter. Stock client Wi-Fi reconnected after the test. |
| Kernel ABI | All 7,213 baseline vmlinux exports retained their CRC, export type and namespace. |
| USB SDR, Bluetooth and serial | Modules built and checked for versioned imports. External hardware testing is pending. |
| ALFA AWUS036ACM | The MT7612U module and its dependencies built locally. Installation and hardware verification are pending. |
| USB HID, USB host and mobile service | Device-level tests are pending. |
| Clean rebuild using this published wrapper | Pending. The verified local build used the same source inputs and separate output directory. |

## Source inputs

Use the OnePlusOSS branch `oneplus/sm8450_v_15.0.0_oneplus_10_pro` and
these precise revisions.

| Source | Revision |
| --- | --- |
| [GKI common](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8450) | `e0e7c434bc44681d775bec0dfefa8297e76c0d12` |
| [Qualcomm platform](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8450) | `449760504b3a75728eb60479f5b34dc51cb263ce` |
| [Build scripts, device tree and vendor modules](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8450) | `877203a7cf9b79973d44a9db716490f95d820110` |

Place the latter repository's `kernel_platform` and `vendor` directories
in the workspace root. Place the two kernel repositories under
`kernel_platform/common` and `kernel_platform/msm-kernel` respectively.
The build uses AOSP Clang `r416183b` and Full LTO. Install Clang under
`kernel_platform/prebuilts-master/clang/host/linux-x86/clang-r416183b`.
If the local host has Python available only as `python3`, put a host
`python` shim to Python 3 on the build PATH.

## Build

The wrapper takes a prepared OnePlus kernel platform and a completed stock
GKI build output. The stock output must contain `common/.config` and
`dist/vmlinux.symvers`. For Debian-family hosts using the host utilities,
create `kernel_platform/build.config.host` with these settings.

```sh
BUILDTOOLS_PREBUILT_BIN=""
LINUX_GCC_CROSS_COMPILE_PREBUILTS_BIN=""
```

To produce the stock output, run `build/build.sh` from the platform directory
with `BUILD_CONFIG=common/build.config.gki.aarch64`,
`BUILD_CONFIG_FRAGMENTS=build.config.host`, `HERMETIC_TOOLCHAIN=0`,
`LTO=full` and an absolute `OUT_DIR` of your choice. Build it from the
unmodified common commit first. Then apply the Bluetooth device-ID patch and
build the port.

```sh
git -C /path/to/kernel_platform/common apply "$PWD/btusb-ub500.patch"
bash build-peripherals.sh /path/to/kernel_platform /path/to/stock_gki
```

The wrapper creates a fresh output directory and checks the CRC, namespace
and export type of each stock kernel export before distributing artifacts.
The `abi_mt7612u` file retains the existing `usb_init_urb` export for the
ordinary MT7612U USB driver. Building the separate MT7612U modules requires
the matching stock wireless module symbol tables for this firmware. This
repository currently documents their build status without shipping OEM
module binaries or a ready-to-flash image.

Keep private partition backups and device logs outside the repository.
