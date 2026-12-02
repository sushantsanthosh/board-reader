"""
build_words.py - rebuild words.txt: common English words, no names, most common first.

    pip install wordfreq nltk names
    python -c "import nltk; [nltk.download(c) for c in ('wordnet','omw-1.4','brown','stopwords')]"
    python tools/build_words.py enable1.txt > words.txt

Steps
1. Start from the ENABLE Scrabble list.
2. Keep words common in real text (wordfreq Zipf >= 2.5 for 3-6 letters, 3.5 for 7-8, 4.0 for 9+).
3. Drop names, places and nationalities:
   - mostly capitalised mid-sentence in the Brown corpus and no ordinary dictionary sense, or
   - on a first-name / surname list with no ordinary lowercase WordNet sense, or
   - a first name (john, peter) that text treats as a name and whose everyday sense is barely used.
4. Sort most common first (the page ranks same-length words by this order).
"""
import sys
from collections import Counter
from nltk.corpus import brown
from wordfreq import zipf_frequency

cap, low = Counter(), Counter()
for sent in brown.sents():
    for i, t in enumerate(sent):
        if i and t.isalpha() and sent[i-1] not in ('``', "\'\'", '(', ':', '.', '?', '!'):
            (cap if t[0].isupper() else low)[t.lower()] += 1
import os, names
from nltk.corpus import wordnet as wn, stopwords
d = os.path.dirname(names.__file__)
ld = lambda f, top=None: [l.split()[0].lower() for l in open(os.path.join(d,f))][:top]
first = set(ld('dist.male.first')) | set(ld('dist.female.first'))
namey = first | set(ld('dist.all.last', 20000))
stop = set(stopwords.words('english'))

def lower_sense_count(w):
    """(has an ordinary lowercase WordNet lemma, how often those senses are used in SemCor)"""
    found, used = False, 0
    for pos in (wn.NOUN, wn.VERB, wn.ADJ, wn.ADV):
        for base in set(wn._morphy(w, pos)):          # every base form, e.g. laws -> laws, law
            for s in wn.synsets(base, pos):
                for l in s.lemmas():
                    if l.name() == base: found = True; used += l.count()
    return found, used

ALLOW = {'hey', 'heck', 'amen', 'yeah', 'okay', 'wow', 'gee', 'ooh', 'yay', 'dang',
         # everyday words that 1960s newspaper text (Brown) mostly capitalises
         'van', 'gene', 'jack', 'nick', 'prince', 'earl', 'delta', 'alpha', 'ivy', 'coral', 'reed',
         'mason', 'walker', 'dale', 'jay', 'victor', 'kitty', 'abbey', 'sterling'}

def is_name(w):
    if w in ALLOW or w in stop: return False
    n = cap[w] + low[w]
    if n >= 3 and cap[w] / n < 0.7: return False      # mostly lowercase in real text: an ordinary word
    mostly_cap = n >= 3   # (and, from the check above, capitalised >= 70% of the time)
    ordinary, used = lower_sense_count(w)
    if w in first:
        # a first name is dropped when text treats it as a name (mostly capitalised) and its
        # everyday sense is barely used: john, jack, peter. robin, ruby, holly, prince stay.
        return mostly_cap and cap[w] / n >= 0.7 and used < 3 and low[w] < 3 if ordinary else True
    if ordinary: return False
    return mostly_cap or w in namey


def need(n): return 2.5 if n <= 6 else 3.5 if n <= 8 else 4.0

if __name__ == '__main__':
    words = [w.strip().lower() for w in open(sys.argv[1]) if w.strip().isalpha() and len(w.strip()) >= 3]
    scored = [(zipf_frequency(w, 'en'), w) for w in words]
    keep = [(f, w) for f, w in scored if f >= need(len(w)) and not is_name(w)]
    keep.sort(key=lambda t: (-t[0], t[1]))
    sys.stdout.write('\n'.join(w for _, w in keep) + '\n')
