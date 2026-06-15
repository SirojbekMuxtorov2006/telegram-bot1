from utils.helpers import split_text


def test_short_text_unchanged():
    assert split_text("hello") == ["hello"]


def test_splits_on_newline():
    long = ("line\n" * 900).strip()          # ~4500 chars
    chunks = split_text(long)
    assert len(chunks) > 1
    assert all(len(c) <= 4096 for c in chunks)


def test_no_content_lost():
    text = "word " * 1000
    chunks = split_text(text)
    joined = " ".join(chunks)
    # Every word must survive
    assert joined.count("word") == 1000
