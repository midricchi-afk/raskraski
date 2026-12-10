import re

from django import template

register = template.Library()


@register.filter
def first_sentence(value):
    """Return the first complete sentence for a consistent card teaser."""
    text = str(value or "").strip()
    match = re.search(r"[.!?](?:\s|$)", text)
    return text[:match.end()].strip() if match else text


@register.filter
def book_sections(value):
    """Split the admin-edited book details into matching expandable sections."""
    headings = {
        "Что внутри книги": "Содержание книги",
        "Руководство для родителей": "Родителям",
        "Руководство для родителей: польза и формат занятий": "Родителям",
        "Для родителей: польза и занятия": "Родителям",
        "Правила игры и польза для мозга": "Правила игры и польза для мозга",
        "Характеристики": "Характеристики книги",
        "Характеристики книги": "Характеристики книги",
        "Частые вопросы": "Частые вопросы",
    }
    sections = []
    title = "Об авторе и книге"
    body = []

    for paragraph in re.split(r"\n\s*\n", str(value or "").strip()):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        heading = headings.get(paragraph.rstrip(":"))
        if heading:
            if body:
                sections.append({"title": title, "body": "\n\n".join(body)})
            title = heading
            body = []
        else:
            body.append(paragraph)

    if body:
        sections.append({"title": title, "body": "\n\n".join(body)})
    return sections
