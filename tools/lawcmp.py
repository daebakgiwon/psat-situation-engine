"""법조문 원문 대조(v0.3) — 지문의 조문이 법령 파일의 원문과 같은지, 허용된 형식 손질(법 이름ㆍ조 기호ㆍ항호 번호)만 빼고 본다."""
import re
CIRCS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"
def lnorm(t):
    t = re.sub(r"(?m)^#.*$", "", t)
    t = re.sub(r"\[(상자|/상자)[^\]]*\]", "", t)
    t = re.sub(r"\[표[^\]]*\].*?\[/표\]", "", t, flags=re.S)
    t = re.sub(r"<[^>\n]{1,20}>", "", t)          # <개정 …>, <상황> 등
    t = re.sub(r"「[^」]*」\s*(제\d+조(의\d+)?(제\d+항)?(제\d+호)?\s*)?(에\s*따른|에\s*따라|에\s*관한\s*규정에\s*따른|의)?\s*", "", t)
    t = re.sub(r"제(○○|□□|△△|◇◇|00|\d+)조(의\d+)?(\([^)\n]*\))?", "제#조", t)
    t = re.sub(r"제\d+항", "제#항", t)
    t = re.sub(r"제\d+호", "제#호", t)
    t = re.sub(r"(?m)^\s*[가-하]\.\s", "", t)
    t = re.sub(r"[" + CIRCS + "]", "", t)
    t = re.sub(r"(?m)^\s*\d+\.\s", "", t)
    t = re.sub(r"[“”‘’'\"]", "", t)
    t = re.sub(r"\s", "", t)
    t = t.replace("ㆍ", "·").replace("・", "·")
    return t
def sentences(t):
    return [s for s in re.split(r"(?<=다\.)|(?<=한다)(?=제#조)", t) if len(s) >= 8]
def diff(passage, source, allow=()):
    src = lnorm(source)
    al = [lnorm(a) for a in allow if a]
    bad = []
    for s in sentences(lnorm(passage)):
        s2 = re.sub(r"^제#조", "", s)
        if s2 in src:
            continue
        if any(a and (a in s2 or s2 in a) for a in al):
            continue
        bad.append(s2)
    return bad
def diff_lines(passage, source, allow=()):
    src = lnorm(source)
    al = [lnorm(a) for a in allow if a]
    bad = []
    for line in passage.splitlines():
        s = re.sub(r"^제#조", "", lnorm(line))
        if len(s) < 6:
            continue
        parts = [p for p in re.split(r"(?<=다\.)", s) if len(p) >= 6]
        for p in parts:
            if p in src or any(a and (a in p or p in a) for a in al):
                continue
            bad.append(p)
    return bad
