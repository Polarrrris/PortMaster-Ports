# PortMaster-Ports

An **unofficial** [PortMaster](https://portmaster.games/) source: with it, PortMaster on your handheld lists, installs
and updates the ports below. It is not made, checked or supported by the PortMaster team. Please report problems with
these ports in their own repositories, not to PortMaster.

| Port | Game files you need | Needs |
|---|---|---|
| [GTA San Andreas](https://github.com/Polarrrris/reSA-PortMaster) (reSA) | PC, version 1.0 | Vulkan 1.3, glibc 2.38 |
| [GTA Vice City](https://github.com/Polarrrris/reVC-PortMaster) (reVC) | PC, classic version | Vulkan, or OpenGL ES |
| [GTA III](https://github.com/Polarrrris/re3-PortMaster) (re3) | PC, classic version | Vulkan, or OpenGL ES |
| [GTA Liberty City Stories](https://github.com/Polarrrris/reLCS-PortMaster) (reLCS) | PS2, American version | Vulkan, glibc 2.38 |
| [GTA Vice City Stories](https://github.com/Polarrrris/reVCS-PortMaster) (reVCS) | PS2, American version | Vulkan, glibc 2.38 |
| [GTA Liberty City Stories, older version](https://github.com/Polarrrris/reLCS-Legacy-PortMaster) (reLCS Legacy) | PS2, converted on a PC | Vulkan, or OpenGL ES |

No game files are included. Each port's page says which ones to copy and where. The ports are for aarch64 and are
played on the R36S (dArkOS); other devices are untested.

## Install

1. Download `010_polarrrris.source.json` from the [latest release](../../releases/latest).
2. Copy it into the `config` folder inside PortMaster's folder. On dArkOS that is `/roms/tools/PortMaster/config/`.
3. Start PortMaster with Wi-Fi on. The ports are in the list with the others.

To remove the source, delete that file. The ports you installed stay.

**GTA III and Vice City** are also in PortMaster's own Multiverse source, under the same names. With this source
installed, PortMaster offers the versions here, marked "(Vulkan)", instead; your game files and saves stay where they
are. An update replaces `re3.ini` or `reVC.ini`, the settings files.

## How it works

`ports.json` lists the repositories. `tools/build.py` reads the latest release of each, checks the zip and writes the
list PortMaster downloads; a GitHub Action runs it every day and makes a release here when something changed. The ports
themselves are downloaded from their own repositories.

New versions of San Andreas are built automatically: its repository calls `.github/workflows/build-port.yml` here every
day. When the game or librw-vulkan has changed, that builds the port and makes a **pre-release** in the port's repository
(`tools/prerelease.py`). The list leaves pre-releases out. Once one was played on a handheld, edit the release and untick
"Set as a pre-release"; the next daily run offers it to everyone.

The games belong to Rockstar Games and Take-Two Interactive. This project is not affiliated with or endorsed by them.
