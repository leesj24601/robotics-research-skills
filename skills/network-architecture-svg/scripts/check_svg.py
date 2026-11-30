"""Check SVG XML and rendered text geometry; visual inspection is still required.

Exit codes: 0 checks passed, 1 layout findings, 2 invalid input/environment error.
--static-only does not assess rendering. Requires playwright + Chromium otherwise.
Direct local <use> references to <text> are checked. Text in reused groups or
symbols, non-visible visibility styles on reused text, nested text references,
unresolved/external references and cycles cause an explicit error.
"""
import argparse
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def check(svg, preview=None, static_only=False):
    root = ET.parse(svg).getroot()
    if root.tag != '{http://www.w3.org/2000/svg}svg':
        raise ValueError('Expected an SVG root with SVG namespace')
    vb = [float(n) for n in root.attrib.get('viewBox', '').replace(',', ' ').split()]
    if len(vb) != 4 or not all(math.isfinite(n) for n in vb) or min(vb[2:]) <= 0:
        raise ValueError('Expected a finite viewBox with positive width and height')
    result = {'svg': str(svg), 'xml': 'valid', 'render': 'not_checked',
              'text_outside_canvas': None, 'text_overlaps': None}
    if static_only:
        return result, 0

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, timeout=15000)
        try:
            page = browser.new_page(viewport={
                'width': max(1, min(4096, math.ceil(vb[2]))),
                'height': max(1, min(4096, math.ceil(vb[3]))),
            }, device_scale_factor=1)
            page.set_default_timeout(15000)
            page.goto(svg.as_uri(), wait_until='load')
            page.evaluate('document.fonts.ready.then(() => true)')
            # Client rectangles incorporate group transforms and the viewBox scale.
            geometry = page.evaluate('''() => {
                const svg = document.documentElement;
                const rect = n => {
                    const b = n.getBoundingClientRect();
                    return {x:b.x, y:b.y, w:b.width, h:b.height};
                };
                const rendered = n => !n.closest('defs, symbol, clipPath, mask') &&
                    getComputedStyle(n).display!=='none' &&
                    getComputedStyle(n).visibility!=='hidden';
                const labels = [...svg.querySelectorAll('text')].filter(rendered)
                    .map(n => ({text:n.textContent, ...rect(n)}));
                const unsupported = [];
                const target = n => {
                    const href = n.getAttribute('href') ||
                        n.getAttributeNS('http://www.w3.org/1999/xlink', 'href') || '';
                    if (!href.startsWith('#')) {
                        unsupported.push('External or missing <use> reference: '+href);
                        return null;
                    }
                    const node = document.getElementById(href.slice(1));
                    if (!node) unsupported.push('Unresolved <use> reference: '+href);
                    return node;
                };
                const hasText = (n, seen=new Set()) => {
                    if (seen.has(n)) {
                        unsupported.push('Cyclic <use> reference');
                        return false;
                    }
                    const next = new Set([...seen, n]);
                    if (n.localName==='text') return true;
                    if (n.localName==='use') {
                        const ref = target(n);
                        return ref ? hasText(ref, next) : false;
                    }
                    return [...n.children].map(c => hasText(c, next)).some(Boolean);
                };
                const uses = [...svg.querySelectorAll('use')].filter(n =>
                    !n.closest('defs, symbol, clipPath, mask') &&
                    getComputedStyle(n).display!=='none');
                for (const use of uses) {
                    const ref = target(use);
                    if (!ref) continue;
                    if (ref.localName==='text') {
                        if ([use, ref, ...ref.querySelectorAll('*')].some(n =>
                                getComputedStyle(n).visibility!=='visible')) {
                            unsupported.push('Unsupported visibility styling on reused text; '+
                                'expand it to ordinary <text> elements before checking');
                            continue;
                        }
                        if (ref.querySelector('use, textPath')) {
                            unsupported.push('Unsupported nested reference in reused text; '+
                                'expand it to ordinary <text> elements before checking');
                            continue;
                        }
                        // Measure the instance, including x/y and ancestor transforms.
                        labels.push({text:ref.textContent, ...rect(use)});
                    } else if (hasText(ref)) {
                        unsupported.push('Unsupported reused text in <'+ref.localName+
                            '>; expand it to ordinary <text> elements before checking');
                    }
                }
                return {canvas:rect(svg), labels:labels.filter(b => b.w>0 && b.h>0), unsupported};
            }''')
            if geometry['unsupported']:
                raise ValueError('; '.join(geometry['unsupported']))
            c = geometry['canvas']
            labels = geometry['labels']
            outside = [b for b in labels if
                       b['x'] < c['x'] - .5 or b['y'] < c['y'] - .5 or
                       b['x'] + b['w'] > c['x'] + c['w'] + .5 or
                       b['y'] + b['h'] > c['y'] + c['h'] + .5]
            overlaps = []
            for i, a in enumerate(labels):
                for b in labels[i + 1:]:
                    dx = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
                    dy = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
                    if dx > 2 and dy > 2:
                        overlaps.append([a['text'], b['text']])
            if preview:
                preview.parent.mkdir(parents=True, exist_ok=True)
                # Chromium can hang on full_page=True for standalone SVGs.
                # Size the viewport to the rendered canvas before normal capture.
                size = {'width': math.ceil(c['x'] + c['w']),
                        'height': math.ceil(c['y'] + c['h'])}
                if min(size.values()) < 1 or max(size.values()) > 8192:
                    raise ValueError('Preview canvas must fit within 8192 pixels per side')
                page.set_viewport_size(size)
                page.screenshot(path=str(preview))
            result.update(render='completed', text_count=len(labels),
                          text_outside_canvas=outside, text_overlaps=overlaps,
                          preview=str(preview) if preview else None)
            return result, int(bool(outside or overlaps))
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('svg', type=Path)
    parser.add_argument('--preview', type=Path, help='PNG screenshot path')
    parser.add_argument('--static-only', action='store_true')
    args = parser.parse_args()
    if args.static_only and args.preview:
        parser.error('--preview requires rendering; remove --static-only')
    svg = args.svg.resolve()
    preview = args.preview.resolve() if args.preview else None
    if preview and (preview == svg or preview.suffix.lower() != '.png'):
        parser.error('--preview must be a distinct .png file')
    try:
        result, code = check(svg, preview, args.static_only)
    except Exception as exc:
        result, code = {'svg': str(svg), 'status': 'error',
                        'checks_complete': False, 'error': str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main())
