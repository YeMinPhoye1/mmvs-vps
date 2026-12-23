"""Prioritize artist and track names before engagement or catalog metadata."""
import re
import unicodedata

def words(s):
    s = unicodedata.normalize("NFC", str(s or "")).lower()
    s = re.sub(r"[\u200b-\u200d\ufeff]", "", s)
    return " ".join("".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in s).split())

def artist(s):
    return words(re.sub(r"(?:\s*[-–—]?\s*(?:\btopic|\bofficial(?: artist channel)?|vevo))+$", "", str(s or "").strip(), flags=re.I))

def clean(s):
    return words(re.sub(r"\s*[\[(|•-]*\s*\b(?:official(?: music video| mv| audio| video| visualizer| lyric video)?|music video|lyric video|audio|lyrics|mv)\b\s*[\])]*\s*$", "", str(s or ""), flags=re.I))

def tier(item, query, mode):
    q=words(query)
    if not q: return 0
    title=str(item.get("title") or "")
    channel=artist(item.get("channel") or item.get("artist"))
    parts=re.split(r"\s+[-–—|:]\s+|[–—|]",title)
    names=[channel]
    if len(parts)>1:
        names.append(artist(parts[0]))
        if channel == artist(parts[-1]): names.append(channel)
    names.extend(artist(x) for x in re.split(r"\s+(?:feat\.?|ft\.?|featuring|x|&)\s+|,\s*",parts[0],flags=re.I) if len(parts)>1)
    def phrase(s):
        return " "+q+" " in " "+s+" "
    def all_tokens(hay):
        return set(q.split()).issubset(hay.split())
    def myanmar(s):
        return bool(re.search(r"[\u1000-\u109f]",q) and q.replace(" ","") in s.replace(" ",""))
    if mode=="artist":
        if channel==q: return 6
        if q in names or clean(parts[-1])==q and len(parts)>1: return 5
        if any(phrase(s) for s in names): return 3
        if any(all_tokens(s) for s in names): return 2
        if any(myanmar(s) for s in names): return 1
        return 0
    whole=words(title)
    tracks=[clean(title),whole]
    if len(parts)>1:
        tracks.append(clean(" ".join(parts[1:])))
        if channel==artist(parts[-1]): tracks.append(clean(parts[0]))
    if q in tracks: return 6
    if channel==q or q in names: return 4
    if len(parts)>1 and artist(parts[0])==channel and phrase(channel) and not phrase(tracks[2]): return 0
    if any(phrase(s) for s in tracks): return 5
    if all_tokens(whole): return 4
    if channel==q or all_tokens(whole+" "+channel): return 3
    if myanmar(whole): return 2
    return 0

def rank(items,query,mode):
    if mode=="lyrics": return items
    rows=[(tier(row,query,mode),row) for row in items if isinstance(row,dict)]
    floor=5 if mode=="artist" and any(k>=5 for k,_ in rows) else 1
    return [row for k,row in sorted(rows,key=lambda p:-p[0]) if k>=floor]
