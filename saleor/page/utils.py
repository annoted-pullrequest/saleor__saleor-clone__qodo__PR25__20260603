from .tasks import mark_pages_search_vector_as_dirty

# Results in update time ~0.2s, consumes ~30 MB
MARK_SEARCH_VECTOR_DIRTY_BATCH_SIZE = 1000
PAGE_EXCERPT_METADATA_KEY = "excerpt"


def get_page_excerpt(page, max_length: int = 160, use_seo_fallback: bool = True) -> str:
    metadata_excerpt = page.metadata.get(PAGE_EXCERPT_METADATA_KEY)
    if not metadata_excerpt:
        metadata_excerpt = page.private_metadata.get(PAGE_EXCERPT_METADATA_KEY)
    if metadata_excerpt:
        return _truncate_excerpt(str(metadata_excerpt).strip(), max_length)

    content_text = _extract_page_content_text(page.content or {})
    if content_text:
        return _truncate_excerpt(content_text, max_length)

    if use_seo_fallback and page.seo_description:
        return _truncate_excerpt(page.seo_description.strip(), max_length)

    return ""


def _extract_page_content_text(content: dict) -> str:
    blocks = content.get("blocks") or []
    text_chunks = []
    for block in blocks:
        data = block.get("data") or {}
        text = data.get("text") or data.get("caption")
        if text:
            text_chunks.append(str(text).strip())
    return " ".join(text_chunks)


def _truncate_excerpt(value: str, max_length: int) -> str:
    if len(value) <= max_length:
        return value
    return f"{value[: max_length - 3].rstrip()}..."


def mark_pages_search_vector_as_dirty_in_batches(page_ids: list[int]):
    """Mark pages as needing search index updates."""
    for i in range(0, len(page_ids), MARK_SEARCH_VECTOR_DIRTY_BATCH_SIZE):
        batch_ids = page_ids[i : i + MARK_SEARCH_VECTOR_DIRTY_BATCH_SIZE]
        mark_pages_search_vector_as_dirty.delay(batch_ids)
