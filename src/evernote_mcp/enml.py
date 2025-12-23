"""ENML (Evernote Markup Language) conversion utilities."""

import re
import html
import markdown


ENML_HEADER = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE en-note SYSTEM "http://xml.evernote.com/pub/enml2.dtd">
<en-note>'''

ENML_FOOTER = '</en-note>'

# Tags not allowed in ENML
FORBIDDEN_TAGS = [
    'script', 'style', 'applet', 'base', 'basefont', 'bgsound', 'blink',
    'button', 'dir', 'embed', 'fieldset', 'form', 'frame', 'frameset',
    'head', 'html', 'iframe', 'ilayer', 'input', 'isindex', 'label',
    'layer', 'legend', 'link', 'marquee', 'menu', 'meta', 'noframes',
    'noscript', 'object', 'optgroup', 'option', 'param', 'plaintext',
    'select', 'textarea', 'xml'
]


def text_to_enml(text: str) -> str:
    """Convert plain text to ENML.
    
    Args:
        text: Plain text content
        
    Returns:
        Valid ENML string
    """
    # Escape HTML entities
    escaped = html.escape(text)
    # Convert newlines to <br/>
    escaped = escaped.replace('\n', '<br/>')
    return f"{ENML_HEADER}{escaped}{ENML_FOOTER}"


def markdown_to_enml(md_content: str) -> str:
    """Convert Markdown to ENML.
    
    Args:
        md_content: Markdown content
        
    Returns:
        Valid ENML string
    """
    # Convert markdown to HTML
    html_content = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'nl2br']
    )
    
    # Sanitize for ENML compliance
    html_content = _sanitize_for_enml(html_content)
    
    return f"{ENML_HEADER}{html_content}{ENML_FOOTER}"


def _sanitize_for_enml(html_content: str) -> str:
    """Remove or replace non-ENML-compliant elements.
    
    Args:
        html_content: HTML string
        
    Returns:
        ENML-compliant HTML string
    """
    result = html_content
    
    # Remove forbidden tags and their content
    for tag in FORBIDDEN_TAGS:
        # Remove opening and closing tags (keep content for non-dangerous tags)
        result = re.sub(f'<{tag}[^>]*>', '', result, flags=re.IGNORECASE)
        result = re.sub(f'</{tag}>', '', result, flags=re.IGNORECASE)
    
    # Remove any remaining attributes that aren't allowed
    # For simplicity, we'll strip class and id attributes
    result = re.sub(r'\s+class="[^"]*"', '', result)
    result = re.sub(r'\s+id="[^"]*"', '', result)
    
    # Ensure self-closing tags are XHTML compliant
    result = re.sub(r'<br>', '<br/>', result)
    result = re.sub(r'<hr>', '<hr/>', result)
    
    return result


def enml_to_text(enml_content: str) -> str:
    """Extract plain text from ENML content.
    
    Args:
        enml_content: ENML string
        
    Returns:
        Plain text content
    """
    # Remove XML declaration and DOCTYPE
    text = re.sub(r'<\?xml[^>]*\?>', '', enml_content)
    text = re.sub(r'<!DOCTYPE[^>]*>', '', text)
    
    # Remove en-note tags
    text = re.sub(r'</?en-note>', '', text)
    
    # Convert br tags to newlines
    text = re.sub(r'<br\s*/?>', '\n', text)
    
    # Remove all remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Unescape HTML entities
    text = html.unescape(text)
    
    return text.strip()
