#!/usr/bin/env python3

from __future__ import annotations

import json
import logging
import re
import urllib.request
from pathlib import Path
from typing import Any

CONTENT_DIR = Path("../project-management-wiki.wiki")
CARDS_FILE = Path("cards.json")

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

logger = logging.getLogger(__name__)

# --------------------------------------------------
# Character normalization & Regexes
# --------------------------------------------------

POLISH_CHARS = str.maketrans(
    {
        "ą": "a", "ć": "c", "ę": "e", "ł": "l", "ń": "n", "ó": "o", "ś": "s", "ź": "z", "ż": "z",
        "Ą": "a", "Ć": "c", "Ę": "e", "Ł": "l", "Ń": "n", "Ó": "o", "Ś": "s", "Ź": "z", "Ż": "z",
    }
)

TITLE_RE = re.compile(
    r"^#\s+(.+)$",
    re.MULTILINE,
)

DEFINITION_RE = re.compile(
    r"##\s+Definicja\s+(.*?)(?:\n##|\Z)",
    re.DOTALL,
)

# Category mappings to keep structure of cards.json
CATEGORY_MAPPING = {
    "Zakupy i kontakt z klientem": "Procurement / kontakt z klientem",
    "Zakupy i kontakt z kielntem": "Procurement / kontakt z klientem",
    "Zakres i wymagania": "Scope i wymagania",
}

# --------------------------------------------------
# Helpers
# --------------------------------------------------

def slugify(text: str) -> str:
    """Convert text into a URL-friendly slug matching wiki file names."""
    text = text.translate(POLISH_CHARS)
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")

def read_markdown(path: Path) -> str:
    """Read a markdown file."""
    return path.read_text(encoding="utf-8")

def write_json_atomic(path: Path, payload: Any) -> None:
    """Write JSON atomically with 2-space indentation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as fh:
        json.dump(
            payload,
            fh,
            ensure_ascii=False,
            indent=2,
        )
    temp_path.replace(path)

# --------------------------------------------------
# Extraction helpers
# --------------------------------------------------

def extract_title(md: str) -> str:
    match = TITLE_RE.search(md)
    return match.group(1).strip() if match else ""

def extract_definition(md: str) -> str:
    """Return the first non-empty paragraph from the Definicja section."""
    match = DEFINITION_RE.search(md)
    if not match:
        return ""
    block = match.group(1)
    paragraphs = [
        p.strip()
        for p in block.split("\n\n")
        if p.strip()
    ]
    for paragraph in paragraphs:
        if paragraph.startswith("**Kategoria:**"):
            continue
        return re.sub(r"\s+", " ", paragraph)
    return ""

def extract_categories_from_file(md: str) -> list[str]:
    """Extract categories from the **Kategoria:** line in individual markdown files."""
    match = re.search(r"\*\*Kategoria:\*\*\s*(.*)", md)
    if not match:
        return []
    cat_line = match.group(1)
    categories = []
    # Find all [CatName](link)
    for cat_match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", cat_line):
        categories.append(cat_match.group(1).strip())
    if not categories:
        # Fallback to comma split if no links
        categories = [c.strip() for c in cat_line.split(",") if c.strip()]
    return categories

def get_fallback_entry_name(path: Path, md: str) -> str:
    """Fallback entry name using filename stem with dashes replaced by spaces."""
    return path.stem.replace("-", " ")

# --------------------------------------------------
# Gemini Summarizer
# --------------------------------------------------

def summarize_definition(text: str) -> str:
    """Summarize the definition using Gemini 2.5 Flash API to fit under 343 characters."""
    try:
        key_path = Path("/Users/citizen/dev/gemini-key")
        if not key_path.exists():
            logger.warning("Gemini key file not found. Falling back to truncation.")
            return text[:340] + "..." if len(text) > 343 else text
            
        key = key_path.read_text(encoding="utf-8").strip()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
        
        prompt = (
            "Skróć/streszcz poniższą definicję po polsku do maksymalnie 343 znaków. "
            "Odpowiedz wyłącznie gotową, skróconą definicją po polsku, bez żadnych komentarzy, wyjaśnień, ani cudzysłowów:\n\n"
            f"{text}"
        )
        
        data = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 1000}
        }
        
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=15) as res:
            resp = json.loads(res.read().decode("utf-8"))
            summary = resp["candidates"][0]["content"]["parts"][0]["text"].strip()
            # Clean up quotes if returned
            if summary.startswith('"') and summary.endswith('"'):
                summary = summary[1:-1].strip()
            # If still longer, truncate as last resort
            if len(summary) > 343:
                summary = summary[:340] + "..."
            return summary
    except Exception as e:
        logger.error("Failed summarizing via Gemini API: %s. Falling back to truncation.", e)
        return text[:340] + "..." if len(text) > 343 else text

# --------------------------------------------------
# Slownik Parser
# --------------------------------------------------

def parse_slownik(content_dir: Path) -> dict[str, dict[str, Any]]:
    """Parse Slownik.md for clean entry names, categories, and short definitions."""
    slownik_path = content_dir / "Slownik.md"
    if not slownik_path.exists():
        logger.warning("Slownik.md not found in %s", content_dir)
        return {}
        
    terms_dict = {}
    content = slownik_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")]
        # Since line starts and ends with |, splitting gives empty string at first and last elements
        if len(parts) < 5:
            continue
        if "Hasło" in parts[1] or "---" in parts[1]:
            continue
            
        entry_part = parts[1]
        category_part = parts[2]
        definition_part = parts[3]
        
        # Match [**Name**](slug) or similar
        entry_match = re.search(r"\[\*\*([^*]+)\*\*\]\(([^)]+)\)", entry_part)
        if not entry_match:
            continue
        entry_name = entry_match.group(1).strip()
        slug = entry_match.group(2).strip()
        
        # Match categories: [CatName](link)
        categories = []
        for cat_match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", category_part):
            categories.append(cat_match.group(1).strip())
            
        terms_dict[slug.lower()] = {
            "entry": entry_name,
            "categories": categories,
            "definition": definition_part
        }
    return terms_dict

# --------------------------------------------------
# Main Build Process
# --------------------------------------------------

def build(
    content_dir: Path = CONTENT_DIR,
    output_file: Path = CARDS_FILE,
) -> None:
    if not content_dir.exists():
        raise FileNotFoundError(
            f"Content directory not found: {content_dir}"
        )
        
    # 1. Parse Slownik.md
    slownik_data = parse_slownik(content_dir)
    logger.info("Parsed %d terms from Slownik.md", len(slownik_data))
    
    # 2. Find all markdown files (excluding those starting with _)
    files = sorted(
        path for path in content_dir.glob("*.md")
        if not path.name.startswith("_")
    )
    logger.info("Found %d markdown files in content directory", len(files))
    
    cards_by_category: dict[str, list[dict[str, str]]] = {}
    
    for path in files:
        slug = path.stem.lower()
        
        # Skip Home, Slownik, and Sciezki-nauki as they are special pages, not terms
        if slug in ("home", "slownik", "sciezki-nauki"):
            continue
            
        original_md = read_markdown(path)
        
        if slug in slownik_data:
            entry = slownik_data[slug]["entry"]
            categories = slownik_data[slug]["categories"]
            definition = slownik_data[slug]["definition"]
        else:
            entry = get_fallback_entry_name(path, original_md)
            categories = extract_categories_from_file(original_md)
            definition = extract_definition(original_md)
            
        if not categories:
            logger.warning("Skipping %s: no categories found", path.name)
            continue
            
        if not definition:
            logger.warning("Skipping %s: no definition found", path.name)
            continue
            
        # Summarize if definition exceeds 343 characters
        if len(definition) > 343:
            logger.info("Summarizing term '%s' (%d chars) using Gemini API", entry, len(definition))
            definition = summarize_definition(definition)
            logger.info("Summarized '%s' to %d chars", entry, len(definition))
            
        # Map to cards.json categories
        for cat in categories:
            mapped_cat = CATEGORY_MAPPING.get(cat, cat)
            if mapped_cat not in cards_by_category:
                cards_by_category[mapped_cat] = []
                
            # Avoid duplicate cards in same category
            if not any(card["entry"] == entry for card in cards_by_category[mapped_cat]):
                cards_by_category[mapped_cat].append({
                    "entry": entry,
                    "definition": definition
                })
                
    # Sort entries within each category alphabetically (case-insensitive)
    for cat in cards_by_category:
        cards_by_category[cat] = sorted(
            cards_by_category[cat],
            key=lambda x: x["entry"].lower()
        )
        
    # Sort categories alphabetically
    sorted_categories = sorted(cards_by_category.keys())
    sorted_cards_by_category = {
        cat: cards_by_category[cat]
        for cat in sorted_categories
    }
    
    # Write cleanly indented JSON to cards.json
    write_json_atomic(output_file, sorted_cards_by_category)
    logger.info(
        "Successfully generated %s with %d categories",
        output_file,
        len(sorted_cards_by_category)
    )

if __name__ == "__main__":
    build()
