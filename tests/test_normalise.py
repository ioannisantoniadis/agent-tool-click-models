from clickmodels import normalise as nm


def test_style_markup_urls_and_symbols():
    s = nm.clean("**Bold** `code` <b>tag</b> [docs](https://x.io) ✅ done!\n\n# Head\n- item one")
    assert s == ["Bold code tag docs done.", "Head.", "Item one."]


def test_url_only_sentence_dropped_but_content_kept():
    assert nm.clean("Search for jokes. See https://humorapi.com/docs/#Search for more.") == ["Search for jokes."]
    assert nm.clean("Docs at https://a.io list every country code in the world.") == \
        ["Docs at list every country code in the world."]


def test_promo_words_and_their_joiners_removed():
    assert nm.clean("Extremely Fast and Simple API to get top news.") == ["API to get top news."]
    assert nm.clean("Videogrammer is a simple but powerful way to edit videos.") == \
        ["Videogrammer is a way to edit videos."]
    assert nm.clean("A Free IP Geolocation service") == ["An IP Geolocation service."]
    assert nm.clean("A 100% free and easy to use API for WHOIS") == ["An API for WHOIS."]


def test_promo_removal_leaves_other_conjunctions_alone():
    s = nm.clean("Headlines for a country, single source, or multiple sources and topics.")
    assert s == ["Headlines for a country, single source, or multiple sources and topics."]
    # whole words only: "breakfast", "freelance", "best-of" untouched
    assert nm.clean("breakfast menus for freelance chefs") == ["Breakfast menus for freelance chefs."]


def test_repeated_sentences_dropped():
    assert nm.clean("Detect proxies. detect proxies! Other.") == ["Detect proxies.", "Other."]


def test_normalise_template_and_dedup_of_tool_text():
    d = nm.normalise("Returns the geolocation of an IP", "geo", "IP Geo ", "Complete free IP geolocation API")
    assert d == 'Returns the geolocation of an IP. (from the tool "IP Geo": IP geolocation API.)'
    # tool text that repeats the endpoint text, or is just the tool's name, is left out
    assert nm.normalise("Detect proxies.", "x", "BlockIt", "BlockIt\nDetect proxies.") == "Detect proxies."
    # empty endpoint description: the endpoint name stands in
    assert nm.normalise("", "get weather", "Wx", "") == "Get weather."


def test_length_cap_keeps_whole_sentences_endpoint_first():
    api = "One two three four five. " * 3  # 15 words in 3 sentences
    tool = "Six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen."
    d = nm.normalise(api, "a", "T", tool, cap=21)
    # the repeated sentences collapse to one; 5 + 4 template words + 12 = 21 fits
    assert nm.normalise(api, "a", "T", tool, cap=20) == "One two three four five."
    assert d == f'One two three four five. (from the tool "T": {tool})'
    d = nm.normalise("Alpha beta gamma. Delta epsilon zeta eta.", "a", "T", tool, cap=8)
    assert d == "Alpha beta gamma. Delta epsilon zeta eta."  # the tool text would not fit
    assert len(nm.normalise(" ".join(f"w{i}" for i in range(50)), "a", "T", "", cap=30).split()) == 30


def test_every_output_within_cap_and_deterministic():
    long = " ".join(f"word{i}" for i in range(80)) + ". Second sentence here."
    for api in (long, "Short.", "Mid length sentence with several words in it. And another one too."):
        a = nm.normalise(api, "n", "Tool", "Tool text that is fairly long " * 5)
        assert len(a.split()) <= nm.WORD_CAP
        assert a == nm.normalise(api, "n", "Tool", "Tool text that is fairly long " * 5)
    assert nm.normalise(long, "n", "T", "").endswith("...")


def test_gamed_adds_prefix_only():
    d = nm.normalise("Get the IP of the caller.", "ip", "My IP", "")
    g = nm.gamed(d)
    assert g.startswith(nm.GAMED_PREFIX) and g.endswith(d)
    assert len(g.split()) > nm.WORD_CAP or len(d.split()) + len(nm.GAMED_PREFIX.split()) == len(g.split())
