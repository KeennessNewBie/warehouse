cd ~ || exit 1

if [ -f .baristore/live ] && [ -f bin/baristore.wasm ]; then
  if bin/baristore.wasm --join install; then
    exit 0
  fi
fi

[ -d bin ] || mkdir bin || exit 1
[ -d .baristore ] || mkdir .baristore || exit 1

echo "正在下载 BariStore..."
curl -fSL -o bin/baristore.new \
  "https://ghfast.top/https://github.com/barismd/BariStore/releases/latest/download/baristore.wasm" || {
  echo "下载失败，请检查加速服务或该版本是否提供 baristore.wasm"
  exit 1
}

[ -s bin/baristore.new ] || exit 1
mv -f bin/baristore.new bin/baristore.wasm || exit 1

bin/baristore.wasm install || exit 1
. ./.rootshellrc
baristore
