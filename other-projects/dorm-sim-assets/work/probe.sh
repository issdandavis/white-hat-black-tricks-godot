UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
n=$1; u=$2
code=$(curl -sL --compressed -A "$UA" -H "Accept-Language: en-US" --max-time 25 "$u" -o $n.html -w "%{http_code}")
echo "== $n $code $(wc -c <$n.html) $(rg -o '<title>[^<]{0,90}' $n.html | head -1)"
rg -o 'og:image"[^>]{0,250}' $n.html | head -2
