import collections

def top_keywords(articles, keywords, top_n=3):
    counter=collections.Counter()
    for art in articles:
        txt=art.get('title','').lower()
        for kw in keywords:
            if kw.lower() in txt:
                counter[kw]+=1
    return counter.most_common(top_n)
