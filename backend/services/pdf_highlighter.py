import fitz
import io
import re
from typing import List

def _generate_search_variants(keyword: str) -> List[str]:
    """Generate search variants for a keyword to handle common variations."""
    variants = [keyword]
    kw_lower = keyword.lower()
    
    # Handle common separators
    if ' ' in keyword:
        variants.append(keyword.replace(' ', ''))
        variants.append(keyword.replace(' ', '-'))
        variants.append(keyword.replace(' ', '_'))
    if '-' in keyword:
        variants.append(keyword.replace('-', ' '))
        variants.append(keyword.replace('-', ''))
    if '_' in keyword:
        variants.append(keyword.replace('_', ' '))
        variants.append(keyword.replace('_', ''))
    
    # Handle common abbreviations
    abbreviations = {
        'machine learning': ['ml', 'm.l.'],
        'deep learning': ['dl', 'd.l.'],
        'natural language processing': ['nlp', 'n.l.p.'],
        'large language model': ['llm', 'l.l.m.'],
        'retrieval augmented generation': ['rag', 'r.a.g.'],
        'mlops': ['ml ops', 'm.l.o.p.s.'],
        'devops': ['dev ops', 'd.e.v.o.p.s.'],
        'ci/cd': ['cicd', 'ci cd', 'continuous integration'],
        'artificial intelligence': ['ai', 'a.i.'],
        'kubernetes': ['k8s', 'kubernetes'],
        'javascript': ['js', 'j.s.'],
        'typescript': ['ts', 't.s.'],
        'python': ['py'],
        'reactjs': ['react.js', 'react js'],
        'nodejs': ['node.js', 'node js'],
        'postgresql': ['postgres', 'psql'],
        'kubernetes': ['k8s'],
        'amazon web services': ['aws', 'a.w.s.'],
        'google cloud platform': ['gcp', 'g.c.p.'],
        'microsoft azure': ['azure'],
    }
    
    for full, abbrs in abbreviations.items():
        if full in kw_lower:
            variants.extend(abbrs)
        for abbr in abbrs:
            if abbr in kw_lower:
                variants.append(full)
    
    # Remove duplicates while preserving order
    seen = set()
    unique = []
    for v in variants:
        if v.lower() not in seen:
            seen.add(v.lower())
            unique.append(v)
    
    return unique

def highlight_keywords_in_pdf(pdf_bytes: bytes, keywords: List[str]) -> bytes:
    """
    Highlight keywords in a PDF and return the modified PDF bytes.
    Uses fuzzy matching to catch variations.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        for keyword in keywords:
            if not keyword.strip():
                continue
            
            # Generate search variants for fuzzy matching
            variants = _generate_search_variants(keyword.strip())
            
            for variant in variants:
                if not variant:
                    continue
                
                # Search for variant (case insensitive)
                text_instances = page.search_for(variant, quads=False)
                
                for inst in text_instances:
                    # Check if already highlighted in this area
                    already_highlighted = False
                    for annot in page.annots() or []:
                        if annot.type[0] == 8:  # Highlight type
                            if abs(annot.rect.y0 - inst.y0) < 5 and abs(annot.rect.x0 - inst.x0) < 10:
                                already_highlighted = True
                                break
                    
                    if not already_highlighted:
                        highlight = page.add_highlight_annot(inst)
                        highlight.set_colors(stroke=(1, 1, 0))  # Yellow highlight
                        highlight.update()
    
    # Save to bytes
    output_buffer = io.BytesIO()
    doc.save(output_buffer, garbage=4, deflate=True)
    doc.close()
    
    return output_buffer.getvalue()

def extract_text_with_positions(pdf_bytes: bytes) -> List[dict]:
    """
    Extract text with position information for each page.
    Returns list of dicts with page_num, text, blocks.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages_data = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        blocks = page.get_text("dict")["blocks"]
        pages_data.append({
            "page_num": page_num,
            "blocks": blocks
        })
    
    doc.close()
    return pages_data