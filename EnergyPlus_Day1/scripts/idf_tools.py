"""Tiny helpers to read/edit EnergyPlus IDF text files (no extra libraries)."""
import re

def split_objects(text):
    """Return list of (class_name_lower, object_text) in file order. Comments are dropped."""
    lines = []
    for ln in text.splitlines():
        lines.append(ln.split('!')[0])
    body = '\n'.join(lines)
    objs = []
    for chunk in body.split(';'):
        c = chunk.strip()
        if not c:
            continue
        cls = c.split(',')[0].strip().lower()
        objs.append((cls, c + ';'))
    return objs

def remove_classes(text, classes):
    classes = {c.lower() for c in classes}
    keep = [o for cls, o in split_objects(text) if cls not in classes]
    return '\n\n'.join(keep) + '\n'

def ddy_design_days(ddy_text, names_contain):
    """Pick SizingPeriod:DesignDay objects from a .ddy whose name contains any given text."""
    out = []
    for cls, o in split_objects(ddy_text):
        if cls == 'sizingperiod:designday':
            name = o.split(',')[1].strip()
            if any(n.lower() in name.lower() for n in names_contain):
                out.append(o)
    return out
