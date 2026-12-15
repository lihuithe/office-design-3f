set -e
"$PY" work/annotate.py
pdftoppm -r 91 -png -singlefile 三楼风水选址分析.pdf work/preview
