"""Isolated optional text-layer indexer. Invoked only for an explicit PDF term."""

import json
import sys


def main() -> None:
    import pypdfium2 as pdfium  # type: ignore[import-untyped,import-not-found]

    term = json.loads(sys.stdin.buffer.readline(1024)).casefold()
    raw = sys.stdin.buffer.read(524289)
    if not term.strip() or len(raw) > 524288:
        raise ValueError("input limit")
    counts = []
    with pdfium.PdfDocument(raw) as doc:
        pages = len(doc)
        if not 1 <= pages <= 200:
            raise ValueError("page limit")
        total = 0
        indexed = 0
        for n in range(pages):
            page = doc[n]
            try:
                layer = page.get_textpage()
                try:
                    total += layer.count_chars()
                    if total > 1_000_000:
                        raise ValueError("text limit")
                    text = layer.get_text_bounded()
                    indexed += bool(text.strip())
                    count = text.casefold().count(term)
                    if count:
                        counts.append({"page": n + 1, "occurrences": count})
                finally:
                    layer.close()
            finally:
                page.close()
    print(json.dumps({"pages": pages, "pages_with_text": indexed, "citations": counts}))


if __name__ == "__main__":
    main()
