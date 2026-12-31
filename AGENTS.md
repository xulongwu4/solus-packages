# AGENTS.md

This repository holds personal package recipes for [Solus](https://getsol.us).
Each top-level directory is one package. The recipe is `<name>/package.yml`.
Patches and extra files go in `<name>/files/`.

The recipes are built with the tooling in a separate clone of
`getsolus/packages`, located at `~/Documents/solus-packages` (called "the
packages clone" below).

Official documentation, which applies unless this file says otherwise:

- [Packaging overview](https://help.getsol.us/docs/packaging/)
- [`package.yml` keys, macros, and variables](https://help.getsol.us/docs/packaging/package.yml)
- [Packaging practices](https://help.getsol.us/docs/packaging/packaging-practices)

## Dependencies

These two rules matter most.

### 1. Use `pkgconfig()` whenever possible

If a library provides a `.pc` file, list it as `pkgconfig(name)`, not as a
`-devel` package. Use an explicit package name only when no pkgconfig name
exists, for example for build tools such as `rust` or `golang`.

```yaml
builddeps  :
    - pkgconfig(libcurl)    # not curl-devel
    - pkgconfig(liblzma)    # not xz-devel
```

To check that a pkgconfig name exists and see which package provides it, run
this in the packages clone:

```sh
PATH=/usr/bin:$PATH go-task pkgconfig -- libcurl liblzma
```

The `PATH` prefix selects the system Python, which has the required `pisi`
module. To go from a package to its pkgconfig names, run
`eopkg info <name>-devel` and read the `Provides` field.

### 2. List only direct dependencies

Keep the lists as short as possible.

- **Direct** means that the package's own build files or source ask for it, for
  example through `dependency()` in Meson, `find_package()` or
  `pkg_check_modules()` in CMake, or `PKG_CHECK_MODULES` in Autotools. Read
  these files to build the list. Do not copy the dependency list of another
  distribution.
- **Do not list indirect dependencies.** A `-devel` package pulls in the
  `-devel` packages it needs. If an indirect dependency is missing, the
  package that should pull it in is probably at fault. If you must work around
  this, add a comment that explains why.
- **Do not list what the build environment already has.** Every build includes
  the `system.devel` component: `gcc`, `make`, `cmake`, `meson`, `autoconf`,
  `automake`, `pkgconf`, `zlib-devel`, `openssl-devel`, and others. To see the
  full list, run `eopkg la -c system.devel`. `git` is not included.
- **Do not list shared libraries in `rundeps`.** They are detected from the
  binaries. Use `rundeps` only for what this detection cannot see: programs the
  package runs, libraries it opens with `dlopen()`, Python modules, fonts, and
  data. Add a comment when the reason is not obvious.
- **Prebuilt binaries are an exception for `builddeps`.** ypkg detects a shared
  library only if it is present in the build root. If a recipe ships a prebuilt
  binary, for example Electron, list the libraries that the binary links to in
  `builddeps`, even though nothing compiles against them. Run
  `readelf -d <binary>` to see them.
- Put dependencies that only the `check` step needs in `checkdeps`.
- Omit `builddeps` or `rundeps` when it would be empty.

Order `builddeps` as follows: `pkgconfig32()`, then `pkgconfig()`, then package
names. Sort each group in ASCII order (uppercase before lowercase).

## Writing `package.yml`

- For examples, see the official recipes in
  [`getsolus/packages`](https://github.com/getsolus/packages/tree/main/packages).
  Paths look like `packages/s/swaync/package.yml`, and Python modules are in
  `packages/py/`. The packages clone has the same files, but they can be out of
  date. Find a package with the same build system. If an example conflicts with
  this file, follow this file.
- Mandatory keys: `name`, `version`, `release`, `source`, `homepage`,
  `license`, `component`, `summary`, `description`.
- Use the upstream name for `name`. Prefix language modules, for example
  `python-`, `perl-`, `ruby-`, or `haskell-`.
- Before adding a package, check that Solus does not already have it:
  `eopkg info <name>`.
- Start `release` at 1. Increase it by 1 for every change to the built package.
  Never decrease or reuse it, because eopkg uses `release`, not `version`, to
  detect updates.
- Prefer a release tarball with its `sha256sum`. For a git source, pin the full
  commit hash, not a tag, because tags can move.
- Use an [SPDX identifier](https://spdx.org/licenses/) for `license`. Use
  `-only` variants only when upstream explicitly says "only". Install the
  license files with `%install_license`.
- Choose `component` from the output of `eopkg lc`.
- Use macros (`%meson_configure`, `%cmake_ninja`, `%cargo_build`,
  `%make_install`, `%install_bin`, `%install_file`, ...) instead of the raw
  commands. Prefer the CMake and Meson macros over the `%ninja_*` macros.
- Set `networking : yes` only when the build must download something, such as
  Cargo, Go, or npm modules.
- Install under `$installdir`. Put default configuration under `/usr/share`, not
  `/etc`.
- Disable static libraries unless they are unavoidable.
- Apply patches in `setup`: `%patch -p1 -i $pkgfiles/<file>.patch`. Name CVE
  fixes `files/security/cve-xxxx-xxxx.patch`.

## Building

Create one symlink per package in the packages clone, then build from there.
`go-task` needs this location to find the Solus `Taskfile.yml`.

```sh
ln -s ~/Documents/github/solus-packages/<name> ~/Documents/solus-packages/packages/custom/<name>
cd ~/Documents/solus-packages/packages/custom/<name>
go-task
```

| Command | Purpose |
| --- | --- |
| `go-task` | Build against the unstable repository |
| `go-task local` | Same, and also use packages from `/var/lib/solbuild/local` |
| `go-task localcp` | Same as `local`, then copy the result to that directory |
| `go-task stable` | Build against the stable repository, for local use |
| `go-task bump` | Increase `release` by 1 |
| `go-task update -- <version> <url>` | Update `version`, `source`, and `release` |
| `go-task clean` | Delete the `.eopkg` files in the current directory |

- Builds run `solbuild` through `sudo`. If `sudo` needs a password, ask the
  user to run the command.
- If a recipe depends on another recipe in this repository, build the dependency
  first with `go-task localcp`. Then build the dependent package with
  `go-task local`. For example, `fcitx5-chinese-addons` needs `libime`.
- Do not use `go-task new`. It writes to `packages/<letter>/` in the packages
  clone. Write the recipe in this repository instead.
- Edit recipes only in this repository. Do not commit the symlinks or anything
  else to the packages clone.

## Before finishing a change

1. Check that every entry in `builddeps` and `rundeps` follows the rules above.
2. Check that `release` was increased if the built package changes.
3. Build the package.
4. Check the file list in `pspec_x86_64.xml` for missing or misplaced files.
5. Check `abi_used_libs` for unexpected libraries.
6. Install the result with `sudo eopkg it *.eopkg` and test basic functions.

If a step was not done, say so. Do not claim that a recipe builds if it was not
built.

## Git

- Commit `package.yml` and `files/`. Build output (`*.eopkg`, `pspec_x86_64.xml`,
  `abi_*`) is ignored on purpose, unlike in the official repository.
- Change one package per commit. Use the Solus message format:
  `<name>: Add at v1.2.3`, `<name>: Update to v1.2.4`, or `<name>: Fix ...`.
