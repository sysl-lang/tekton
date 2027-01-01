#!/usr/bin/env zsh
# Builds Tekton's release tarball and tries the unpacked copy: tekton-<version>-darwin-arm64.tar.gz, a prefix holding
# bin/tekton and share/tekton/{README.md,LICENSE,examples}.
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
# The examples, with the files they read beside them.
cp $root/sh/sysl/tekton/script/*.sl $root/sh/sysl/tekton/script/*.obj $root/sh/sysl/tekton/script/*.json $work/$name/share/tekton/examples/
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
