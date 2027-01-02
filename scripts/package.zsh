#!/usr/bin/env zsh
# Builds Tekton's release tarball and tries the unpacked copy: tekton-<version>-darwin-arm64.tar.gz, a prefix holding
# bin/tekton, libexec/*.dylib and share/tekton/{README.md,LICENSE,licenses,examples}.
#
# The package carries Manifold and what Manifold needs (oneTBB), because a new major version of either of them
# takes away the file the program is linked with. They come from where pkg-config finds them, so PKG_CONFIG_PATH chooses
# the version. libuv and SDL3 stay Homebrew's.
#
#     zsh scripts/package.zsh [out-dir]        out-dir is dist/ unless said
#
# It tags nothing and uploads nothing: it prints the tarball's SHA-256 and stops.
set -eu
root=${0:A:h:h}
out=${${1:-$root/dist}:A}
version=$(grep -m1 '^ *version *=' $root/sysl.hocon | cut -d'"' -f2)
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || { print -u2 "package.zsh: only macOS on Apple silicon is built"; exit 1 }

work=$(mktemp -d)
trap 'rm -rf $work' EXIT
name=tekton-$version
mkdir -p $out $work/$name/bin $work/$name/share/tekton/examples $work/try
( cd $root && sysl build . -o $work/$name/bin/tekton )
cp $root/README.md $root/LICENSE $work/$name/share/tekton/

# The libraries the package carries, each with its licence, and every reference to one turned to the carried copy.
carried='/lib(manifoldc?|tbb)\.[0-9.]*dylib$'
mkdir -p $work/$name/libexec $work/$name/share/tekton/licenses
places=()
for library in manifold tbb
do
    prefix=$(pkg-config --variable=prefix $library)
    places+=$(pkg-config --variable=libdir $library)
    licence=($prefix/LICENSE*(N))
    (( $#licence )) || { print -u2 "package.zsh: $library has no licence in $prefix"; exit 1 }
    cp $licence[1] $work/$name/share/tekton/licenses/$library.txt
done
waiting=($work/$name/bin/tekton)
while (( $#waiting ))
do
    file=$waiting[1]
    shift waiting
    for wanted in $(otool -L $file | sed 1d | awk '{print $1}' | grep -E $carried || true)
    do
        library=${wanted:t}
        if [[ ! -e $work/$name/libexec/$library ]]
        then
            found=($^places/$library(N))
            (( $#found )) || { print -u2 "package.zsh: $library is not in $places"; exit 1 }
            cp -L $found[1] $work/$name/libexec/$library
            chmod u+w $work/$name/libexec/$library
            waiting+=$work/$name/libexec/$library
        fi
        if [[ $file == */libexec/$library ]]
        then install_name_tool -id @loader_path/$library $file 2> /dev/null
        elif [[ $file == */libexec/* ]]
        then install_name_tool -change $wanted @loader_path/$library $file 2> /dev/null
        else install_name_tool -change $wanted @loader_path/../libexec/$library $file 2> /dev/null
        fi
    done
    codesign --force --sign - $file 2> /dev/null
done
# Nothing else may come from outside the system but libuv and SDL3.
outside=$(otool -L $work/$name/bin/tekton $work/$name/libexec/*.dylib | grep '^[[:space:]]' | awk '{print $1}' |
    grep -vE '^(/usr/lib/|/System/|@loader_path/)|/lib(uv|SDL3)\.[0-9.]*dylib$' || true)
[[ -z $outside ]] || { print -u2 "package.zsh: the package needs $outside"; exit 1 }
# The examples, with the files they read beside them.
for file in $root/sh/sysl/tekton/script/*(.)
do
    [[ $file == *.sysl ]] || cp $file $work/$name/share/tekton/examples/
done
# What examples import is in folders there, whose scripts are no examples and show nothing.
for folder in $root/sh/sysl/tekton/script/*(/N) do cp -R $folder $work/$name/share/tekton/examples/; done
tar -czf $out/$name-darwin-arm64.tar.gz -C $work $name

# The unpacked copy, away from the repository.
tar -xzf $out/$name-darwin-arm64.tar.gz -C $work/try
cd $work/try/$name
[[ $(bin/tekton --version) == "tekton $version" ]] || { print -u2 "package.zsh: the version is not $version"; exit 1 }
for example in share/tekton/examples/*.sl
do
    bin/tekton --report $example > $work/report.json 2> $work/said.txt || { print -u2 "package.zsh: ${example:t} fails: $(tail -1 $work/said.txt)"; exit 1 }
    print "${example:t}: made"
done
bin/tekton --picture $work/picture.png share/tekton/examples/hook.sl 2> /dev/null
[[ -s $work/picture.png ]] || { print -u2 "package.zsh: no picture"; exit 1 }
print "$out/$name-darwin-arm64.tar.gz"
shasum -a 256 $out/$name-darwin-arm64.tar.gz | cut -d' ' -f1
