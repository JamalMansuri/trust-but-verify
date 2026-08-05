# Installation

beacon ships as a single static binary with no runtime dependencies.

## macOS / Linux

Download the release tarball for your platform, unpack it, and move the
binary somewhere on your PATH:

    tar -xzf beacon_1.4.2_darwin_arm64.tar.gz
    sudo mv beacon /usr/local/bin/

Verify the install with `beacon version`.

## From source

Building from source requires Go 1.22 or newer:

    go install github.com/beacon-hq/beacon@latest

Once installed, head to the [quickstart](quickstart.md). If the binary
refuses to start at all, see [troubleshooting](troubleshooting.md).
