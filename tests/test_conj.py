"""Golden tests against the built database (run `uv run python -m conj.build` first)."""

import pytest

from conj.compound import conjugate
from conj.db import DB
from conj.normalize import fold, it_orthography
from conj.search import resolve, search


@pytest.fixture(scope="session")
def db():
    return DB()


def cell(db, lang, lemma, tense, person=None, aux=None):
    hits = search(db, f"{lang}:{lemma}", limit=1)
    assert hits, lemma
    conj = conjugate(db, resolve(db, hits[0]), aux)
    for c in conj.tables[tense]:
        if c.person == person:
            return (c.pron + c.form).strip()
    raise KeyError((lemma, tense, person))


# ------------------------------------------------------------------ French
@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("être", "IND.PRS", "1s", "je suis"),
    ("être", "IND.PST", "3p", "ils/elles furent"),
    ("être", "SBJV.PRS", "1p", "que nous soyons"),
    ("être", "PRF.IND.PRS", "1s", "j'ai été"),
    ("avoir", "IND.PRS", "1s", "j'ai"),
    ("avoir", "IND.FUT", "2p", "vous aurez"),
    ("aller", "IND.PRS", "3p", "ils/elles vont"),
    ("aller", "PRF.IND.PRS", "1s", "je suis allé(e)"),
    ("aller", "PRF.IND.PRS", "1p", "nous sommes allé(e)s"),
    ("aller", "SBJV.PRS", "3s", "qu'il/elle aille"),
    ("finir", "IND.PRS", "1p", "nous finissons"),
    ("finir", "SBJV.IPFV", "3s", "qu'il/elle finît"),
    ("se lever", "IND.PRS", "1s", "je me lève"),
    ("se lever", "PRF.IND.PRS", "3s", "il/elle s'est levé(e)"),
    ("se lever", "IMP", "2s", "lève-toi"),
    ("s'asseoir", "PRF.IND.PRS", "2s", "tu t'es assis(e)"),
    ("habiller", "IND.PRS", "1s", "j'habille"),
    ("s'en aller", "IND.PRS", "1s", "je m'en vais"),
    ("s'en aller", "PRF.IND.PRS", "1s", "je m'en suis allé(e)"),
    ("s'en aller", "PRF.IND.PRS", "1p", "nous nous en sommes allé(e)s"),
])
def test_french(db, lemma, tense, person, expected):
    assert cell(db, "fr", lemma, tense, person) == expected


def test_french_nonfinite(db):
    assert cell(db, "fr", "aller", "PRF.INF") == "être allé(e)(s)"
    assert cell(db, "fr", "parler", "GER") == "en parlant"
    assert cell(db, "fr", "se lever", "GER") == "en se levant"


# ------------------------------------------------------------------ Italian
@pytest.mark.parametrize("lemma,tense,person,expected,aux", [
    ("essere", "IND.PRS", "1s", "io sono", None),
    ("essere", "IND.PRS", "1p", "noi siamo", None),
    ("essere", "PRF.IND.PRS", "1s", "io sono stato/a", None),
    ("andare", "IND.PRS", "3p", "loro vanno", None),
    ("andare", "IND.FUT", "1s", "io andrò", None),
    ("andare", "PRF.IND.PRS", "1p", "noi siamo andati/e", None),
    ("venire", "IND.PRS", "1s", "io vengo", None),
    ("venire", "IND.PST", "3s", "lui/lei venne", None),
    ("correre", "PRF.IND.PRS", "1s", "io sono corso/a", "essere"),
    ("correre", "PRF.IND.PRS", "1s", "io ho corso", "avere"),
    ("alzarsi", "IND.PRS", "1s", "io mi alzo", None),
    ("alzarsi", "PRF.IND.PRS", "3s", "lui/lei si è alzato/a", None),
    ("andarsene", "PRF.IND.PRS", "3s", "lui/lei se n'è andato/a", None),
    ("dare", "IND.PRS", "3s", "lui/lei dà", None),
    ("finire", "IND.PRS", "1s", "io finisco", None),
    ("parlare", "IND.PST", "3s", "lui/lei parlò", None),
    ("parlare", "SBJV.PRS", "1p", "che noi parliamo", None),
])
def test_italian(db, lemma, tense, person, expected, aux):
    assert cell(db, "it", lemma, tense, person, aux) == expected


def test_italian_dual_auxiliary(db):
    verb = db.get("it", "correre")
    assert set(verb.aux) == {"essere", "avere"}


# ------------------------------------------------------------------ English
@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("be", "IND.PRS", "1s", "I am"),
    ("be", "IND.PRS", "2s", "you are"),
    ("be", "IND.PST", "3s", "he/she/it was"),
    ("be", "SBJV.IPFV", "1s", "if I were"),
    ("go", "IND.PST", "1p", "we went"),
    ("go", "PRF.PRS", "3s", "he/she/it has gone"),
    ("go", "PROG.PRS", "1s", "I am going"),
    ("have", "IND.PRS", "3s", "he/she/it has"),
    ("walk", "PRF.PST", "3p", "they had walked"),
    ("walk", "FUT", "1s", "I will walk"),
    ("can", "IND.PST", "1s", "I could"),
])
def test_english(db, lemma, tense, person, expected):
    assert cell(db, "en", lemma, tense, person) == expected


def test_modals_have_no_periphrastic_tenses(db):
    conj = conjugate(db, db.get("en", "can"))
    assert "PRF.PRS" not in conj.tables and "IMP" not in conj.tables


# ------------------------------------------------------------------ Spanish
@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("ser", "IND.PRS", "1s", "yo soy"),
    ("ser", "IND.PST", "3s", "él/ella/usted fue"),
    ("ir", "IND.PRS", "3p", "ellos/ellas/ustedes van"),
    ("hablar", "IND.PRS", "2s", "tú hablas"),  # tagged "informal": must not be dropped
    ("hablar", "PRF.IND.PRS", "1s", "yo he hablado"),
    ("hablar", "SBJV.IPFV", "1s", "que yo hablara / hablase"),
    ("hablar", "IMP", "3s", "(usted) hable"),
    ("hablar", "IMP.NEG", "2s", "no hables"),
    ("tener", "IND.PRS", "1s", "yo tengo"),
    ("quejarse", "IND.PRS", "1s", "yo me quejo"),
    ("quejarse", "PRF.IND.PRS", "3s", "él/ella/usted se ha quejado"),
    ("quejarse", "IMP.NEG", "2s", "no te quejes"),
])
def test_spanish(db, lemma, tense, person, expected):
    assert cell(db, "es", lemma, tense, person) == expected


def test_spanish_nonfinite(db):
    assert cell(db, "es", "hablar", "PTCP.PST") == "hablado"  # not the four gendered forms
    assert cell(db, "es", "quejarse", "GER") == "quejándose"
    assert cell(db, "es", "quejarse", "PRF.GER") == "habiéndose quejado"
    assert cell(db, "es", "quejarse", "PRF.INF") == "haberse quejado"


# ------------------------------------------------------------------ Portuguese
@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("ser", "IND.PRS", "1s", "eu sou"),
    ("falar", "IND.PST", "3s", "ele/ela/você falou"),
    ("falar", "IND.PLPF", "1s", "eu falara"),
    ("falar", "PRF.IND.PRS", "1s", "eu tenho falado"),
    ("falar", "SBJV.IPFV", "1p", "se nós falássemos"),
    ("falar", "SBJV.FUT", "1s", "quando eu falar"),
    ("falar", "PRF.SBJV.FUT", "3p", "quando eles/elas/vocês tiverem falado"),
    ("falar", "INF.PERS", "2s", "tu falares"),
    ("falar", "IMP.NEG", "2s", "não fales"),
    ("pôr", "IND.PRS", "1s", "eu ponho"),
])
def test_portuguese(db, lemma, tense, person, expected):
    assert cell(db, "pt", lemma, tense, person) == expected


def test_portuguese_nonfinite(db):
    assert cell(db, "pt", "falar", "PTCP.PST") == "falado"
    assert cell(db, "pt", "falar", "PRF.GER") == "tendo falado"


def test_accent_marks_the_form(db):
    """hablé (preterite) must not also match hable (subjunctive)."""
    conj = conjugate(db, db.get("es", "hablar"))
    assert conj.find("hablé") == [("IND.PST", "1s")]


def test_no_ipa_in_forms(db):
    conj = conjugate(db, db.get("fr", "parler"))
    assert all("ʁ" not in c.form for c in conj.tables["IND.PRS"])


# ------------------------------------------------------------------ lookup
@pytest.mark.parametrize("form,lang,lemma", [
    ("parlerions", "fr", "parler"),
    ("vengo", "it", "venire"),
    ("went", "en", "go"),
    ("fusse", "fr", "être"),
    ("parlo", "it", "parlare"),  # accent-insensitive: parlò
    ("hablé", "es", "hablar"),
    ("falássemos", "pt", "falar"),
    ("ponho", "pt", "pôr"),
    ("ging", "de", "gehen"),
    ("gingst", "de", "gehen"),
    ("aufstehe", "de", "aufstehen"),  # subordinate-clause form: searchable, not shown
    ("stehe auf", "de", "aufstehen"),
])
def test_reverse_lookup(db, form, lang, lemma):
    hits = search(db, form, lang)
    assert hits[0].lemma == lemma and hits[0].via in ("form", "lemma")


def test_fuzzy_and_prefix(db):
    assert search(db, "allr", "fr")[0].lemma == "aller"
    assert search(db, "se lev", "fr")[0].lemma == "se lever"


# ------------------------------------------------------------------ German
@pytest.mark.parametrize("lemma,tense,person,expected,aux", [
    ("sein", "IND.PRS", "1s", "ich bin", None),
    ("sein", "IND.PST", "2p", "ihr wart", None),
    ("sein", "SBJV.PRS", "3s", "er/sie/es sei", None),
    ("sein", "SBJV.IPFV", "1s", "ich wäre", None),
    ("sein", "PRF.IND.PRS", "1s", "ich bin gewesen", None),
    ("haben", "PRF.IND.PRS", "3s", "er/sie/es hat gehabt", None),
    ("gehen", "IND.PRS", "3s", "er/sie/es geht", None),
    ("gehen", "PRF.IND.PRS", "1s", "ich bin gegangen", None),
    ("gehen", "PRF.IND.PST", "1p", "wir waren gegangen", None),
    ("gehen", "PRF.SBJV.IPFV", "3s", "er/sie/es wäre gegangen", None),
    ("gehen", "FUT.I", "2s", "du wirst gehen", None),
    ("gehen", "FUT.II", "1s", "ich werde gegangen sein", None),
    ("gehen", "COND.WUERDE", "3p", "sie/Sie würden gehen", None),
    ("machen", "PRF.IND.PRS", "1s", "ich habe gemacht", None),
    ("machen", "SBJV.IPFV", "1s", "ich machte", None),  # weak Konjunktiv II ("formal rare")
    ("aufstehen", "IND.PRS", "1s", "ich stehe auf", None),
    ("aufstehen", "PRF.IND.PRS", "1s", "ich bin aufgestanden", None),  # sein first
    ("aufstehen", "PRF.IND.PRS", "1s", "ich habe aufgestanden", "haben"),
    ("aufstehen", "IMP", "3p", "stehen Sie auf", None),
    ("gehen", "IMP", "1p", "gehen wir", None),
    ("sein", "IMP", "3p", "seien Sie", None),
])
def test_german(db, lemma, tense, person, expected, aux):
    assert cell(db, "de", lemma, tense, person, aux) == expected


def test_german_nonfinite(db):
    assert cell(db, "de", "aufstehen", "INF.ZU") == "aufzustehen"
    assert cell(db, "de", "gehen", "INF.ZU") == "zu gehen"
    assert cell(db, "de", "gehen", "PRF.INF") == "gegangen sein"
    assert cell(db, "de", "gehen", "PTCP.PST") == "gegangen"


def test_german_dual_auxiliary_and_modals(db):
    fahren = conjugate(db, resolve(db, search(db, "de:fahren", limit=1)[0]))
    assert fahren.aux_options == ["sein", "haben"]
    koennen = conjugate(db, resolve(db, search(db, "de:können", limit=1)[0]))
    assert "IMP" not in koennen.tables


@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("sich freuen", "IND.PRS", "1s", "ich freue mich"),
    ("sich freuen", "PRF.IND.PRS", "2s", "du hast dich gefreut"),
    ("sich freuen", "FUT.I", "1p", "wir werden uns freuen"),
    ("sich freuen", "FUT.II", "3s", "er/sie/es wird sich gefreut haben"),
    ("sich freuen", "COND.WUERDE", "2p", "ihr würdet euch freuen"),
    ("sich freuen", "IMP", "2p", "freut euch"),
    ("sich freuen", "IMP", "3p", "freuen Sie sich"),
    ("sich anziehen", "IND.PRS", "1s", "ich ziehe mich an"),
    ("sich anziehen", "PRF.IND.PRS", "1s", "ich habe mich angezogen"),
    ("sich anziehen", "IMP", "1p", "ziehen wir uns an"),
    ("sich beeilen", "PRF.IND.PRS", "1s", "ich habe mich beeilt"),  # haben, though beeilen lists sein
])
def test_german_reflexives(db, lemma, tense, person, expected):
    assert cell(db, "de", lemma, tense, person) == expected


def test_german_reflexive_nonfinite_and_search(db):
    assert cell(db, "de", "sich anziehen", "INF.ZU") == "sich anzuziehen"
    assert cell(db, "de", "sich freuen", "INF.ZU") == "sich zu freuen"
    assert cell(db, "de", "sich freuen", "PRF.INF") == "sich gefreut haben"
    top = [h.lemma for h in search(db, "sich fre", "de")[:3]]
    assert "sich freuen" in top and "sich freihaben" not in top
    hit = search(db, "sich auf den Weg machen", "de")[0]
    assert hit.id > 0  # stored idiom, not generated


def test_german_ranking_ignores_particles(db):
    # Separable verbs used to score as their base (habe frei as haben, stehe auf as auf).
    # Homographs still count (freien shares freie/freien with the adjective frei).
    assert search(db, "stehen", "de")[0].lemma == "stehen"
    top = [h.lemma for h in search(db, "fre", "de")[:3]]
    assert "freuen" in top and "freihaben" not in top


def test_german_search_only_forms_are_not_shown(db):
    conj = conjugate(db, resolve(db, search(db, "de:aufstehen", limit=1)[0]))
    assert "SEARCH" not in conj.tables
    assert conj.find("aufstehe") == []


# ------------------------------------------------------------------ Russian
@pytest.mark.parametrize("lemma,tense,person,expected", [
    ("говорить", "IND.PRS", "1s", "я говорю́"),
    ("говорить", "IND.PRS", "3p", "они говоря́т"),
    ("говорить", "IND.PST", "1s", "я говори́л(а)"),
    ("говорить", "IND.PST", "3s", "он/она/оно говори́л / говори́ла / говори́ло"),
    ("говорить", "IND.PST", "1p", "мы говори́ли"),
    ("говорить", "IND.FUT", "2s", "ты бу́дешь говори́ть"),
    ("говорить", "COND.BY", "1s", "я говори́л(а) бы"),
    ("говорить", "IMP", "2p", "говори́те"),
    ("сказать", "IND.FUT", "1s", "я скажу́"),
    ("идти", "IND.PST", "1s", "я шёл / шла"),        # irregular; no stress mark on one syllable
    ("идти", "IND.PST", "3p", "они шли"),
    ("учиться", "IND.PRS", "1s", "я учу́сь"),
    ("учиться", "IND.PST", "2s", "ты учи́лся / учи́лась"),
    ("быть", "IND.PRS", "1s", "я есть"),             # not е́смь / jestʹ
    ("быть", "IND.FUT", "1s", "я бу́ду"),
    ("дать", "IND.FUT", "2s", "ты дашь"),
])
def test_russian(db, lemma, tense, person, expected):
    assert cell(db, "ru", lemma, tense, person) == expected


def test_russian_aspect_and_nonfinite(db):
    say = conjugate(db, resolve(db, search(db, "ru:сказать", limit=1)[0]))
    assert "IND.PRS" not in say.tables  # perfective: no present
    assert say.aspect == "pf" and say.partners == ["говори́ть"]
    talk = conjugate(db, resolve(db, search(db, "ru:говорить", limit=1)[0]))
    assert talk.title == "говори́ть" and talk.aspect == "impf"
    assert talk.partners == ["сказа́ть", "поговори́ть"]
    assert cell(db, "ru", "говорить", "GER") == "говоря́"
    assert cell(db, "ru", "говорить", "PTCP.PASS.PST") == "говорённый"


@pytest.mark.parametrize("form,lemma", [
    ("говорю", "говорить"), ("говорила", "говорить"), ("скажу", "сказать"),
    ("шла", "идти"), ("учусь", "учиться"),
])
def test_russian_reverse_lookup(db, form, lemma):
    hits = search(db, form, "ru")
    assert hits[0].lemma == lemma and hits[0].via in ("form", "lemma")


def test_russian_partners_are_not_indexed_as_forms(db):
    # говорить lists сказать as its partner; searching сказать must find сказать itself.
    assert all(h.lemma == "сказать" for h in search(db, "сказать", "ru")[:1])
    assert not [v for v in db.reverse("сказать", "ru") if v.lemma == "говорить"]


def test_p_cycles_through_aspect_partners(db):
    import asyncio

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db, query="ru:говорить")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape")
            await pilot.pause()
            footer = [k.description for k in app.query("FooterKey")]
            assert "Aspect" in footer and "Compounds" not in footer  # nothing to hide in Russian
            assert max(k.region.right for k in app.query("FooterKey")) <= 80
            seen = []
            for _ in range(4):
                await pilot.press("p")
                await pilot.pause()
                seen.append(app.conj.verb.lemma)
            assert seen == ["сказать", "говорить", "поговорить", "говорить"]
    asyncio.run(run())


# ------------------------------------------------------------------ normalization
@pytest.mark.parametrize("raw,std", [
    ("córro", "corro"), ("correrà", "correrà"), ("pàrla", "parla"), ("dà", "dà"),
    ("fà", "fa"), ("può", "può"), ("mi àlzo", "mi alzo"), ("correrèbbe", "correrebbe"),
])
def test_it_orthography(raw, std):
    assert it_orthography(raw) == std


def test_fold():
    assert fold("Parlò") == "parlo"
    assert fold("heißen") == "heissen"
    assert fold("говори́ть") == "говорить"  # stress marks don't matter
    assert fold("ёлка") == "елка"
    assert fold("мой") != fold("мои")  # й is a letter, not и + breve
    assert fold("s’asseoir") == "s'asseoir"


# ------------------------------------------------------------------ TUI
def test_ctrl_q_quits_from_search_box(db):
    import asyncio

    from textual.widgets import Input

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db)
        async with app.run_test() as pilot:
            await pilot.pause()
            assert isinstance(app.focused, Input)
            await pilot.press("q")  # typed, not a quit
            await pilot.pause()
            assert app.is_running
            assert app.query_one("#search", Input).value == "q"
            await pilot.press("ctrl+q")
            await pilot.pause()
            assert not app.is_running

    asyncio.run(run())


def test_escape_leaves_search_box_then_q_quits(db):
    import asyncio

    from textual.widgets import Input

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db)
        async with app.run_test() as pilot:
            await pilot.pause()
            await pilot.press("p", "a", "r", "l", "e", "r")
            await pilot.pause(0.3)
            await pilot.press("escape")
            await pilot.pause()
            assert not isinstance(app.focused, Input)
            await pilot.press("escape")  # a second Esc stays out of the search box
            await pilot.pause()
            assert not isinstance(app.focused, Input)
            await pilot.press("q")  # asks first
            await pilot.pause()
            assert app.is_running
            await pilot.press("y")
            await pilot.pause()
            assert not app.is_running

    asyncio.run(run())


# ------------------------------------------------------------------ first-run download
def _fake_release(tmp_path):
    import gzip
    import hashlib
    import sqlite3

    raw = tmp_path / "src.sqlite"
    sqlite3.connect(raw).execute("CREATE TABLE t(x)").connection.commit()
    gz = tmp_path / "conj.sqlite.gz"
    gz.write_bytes(gzip.compress(raw.read_bytes()))
    return gz.as_uri(), hashlib.sha256(gz.read_bytes()).hexdigest()


def test_downloads_database_when_none_is_packaged(tmp_path, monkeypatch):
    from conj import db as dbmod

    url, sha = _fake_release(tmp_path)
    monkeypatch.delenv("CONJ_DB", raising=False)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setenv("CONJ_DB_URL", url)
    monkeypatch.setattr(dbmod, "PACKAGED", tmp_path / "missing.sqlite.gz")
    monkeypatch.setattr(dbmod, "DATA_SHA256", sha)
    path = dbmod.db_path()
    assert path == tmp_path / "cache" / "conj" / f"conj-{dbmod.DATA_TAG}.sqlite"
    assert path.read_bytes().startswith(b"SQLite format 3")
    assert [p.name for p in path.parent.iterdir()] == [path.name]  # no leftover .gz/.part
    assert dbmod.db_path() == path  # second run: no download


def test_download_rejects_bad_checksum(tmp_path, monkeypatch):
    from conj import db as dbmod

    url, _ = _fake_release(tmp_path)
    monkeypatch.delenv("CONJ_DB", raising=False)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setenv("CONJ_DB_URL", url)
    monkeypatch.setattr(dbmod, "PACKAGED", tmp_path / "missing.sqlite.gz")
    monkeypatch.setattr(dbmod, "DATA_SHA256", "0" * 64)
    with pytest.raises(FileNotFoundError, match="checksum mismatch"):
        dbmod.db_path()
    assert not list((tmp_path / "cache" / "conj").iterdir())


def test_glosses_skip_alternative_form_senses(db):
    """estudar has an Internet-euphemism sense "alternative form of estuprar": not a meaning."""
    assert db.get("pt", "estudar").glosses == ["to study"]
    # ...but an entry with nothing else keeps its pointer.
    assert "realize" in db.get("en", "realise").glosses[0]


def _isolated(tmp_path, monkeypatch, packaged, sha, url):
    from conj import db as dbmod

    monkeypatch.delenv("CONJ_DB", raising=False)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setenv("CONJ_DB_URL", url)
    monkeypatch.setattr(dbmod, "PACKAGED", packaged)
    monkeypatch.setattr(dbmod, "DATA_SHA256", sha)
    return dbmod


def test_packaged_copy_of_the_pinned_release_is_used(tmp_path, monkeypatch):
    url, sha = _fake_release(tmp_path)
    packaged = tmp_path / "conj.sqlite.gz"  # the release file itself
    dbmod = _isolated(tmp_path, monkeypatch, packaged, sha, (tmp_path / "nowhere.gz").as_uri())
    assert dbmod.db_path().name == f"conj-{dbmod.DATA_TAG}.sqlite"  # no download attempted


def test_stale_packaged_copy_is_ignored(tmp_path, monkeypatch, capsys):
    import gzip

    url, sha = _fake_release(tmp_path)
    stale = tmp_path / "stale.sqlite.gz"
    stale.write_bytes(gzip.compress(b"an older release"))
    dbmod = _isolated(tmp_path, monkeypatch, stale, sha, url)
    path = dbmod.db_path()
    assert path.read_bytes().startswith(b"SQLite format 3")  # the downloaded release
    assert "ignoring it" in capsys.readouterr().err


# ------------------------------------------------------------------ generated ES/PT pronominals
@pytest.mark.parametrize("lang,lemma,tense,person,expected", [
    ("es", "levantarse", "IND.PRS", "1s", "yo me levanto"),
    ("es", "levantarse", "PRF.IND.PRS", "3s", "él/ella/usted se ha levantado"),
    ("es", "levantarse", "IMP", "2s", "levántate"),
    ("es", "levantarse", "IMP", "1p", "levantémonos"),
    ("es", "levantarse", "IMP", "2p", "levantaos"),
    ("es", "levantarse", "IMP.NEG", "2s", "no te levantes"),
    ("es", "vestirse", "IMP", "2p", "vestíos"),
    ("es", "irse", "IMP", "2p", "idos"),
    ("es", "reírse", "IND.PRS", "1s", "yo me río"),  # Wiktionary's own table says "me reo"
    ("pt", "levantar-se", "IND.PRS", "1s", "eu me levanto"),
    ("pt", "levantar-se", "PRF.IND.PRS", "1s", "eu tenho me levantado"),
    ("pt", "levantar-se", "IMP", "3s", "(você) levante-se"),
    ("pt", "levantar-se", "IMP", "1p", "levantemo-nos"),
    ("pt", "levantar-se", "IMP.NEG", "2s", "não te levantes"),
    ("pt", "levantar-se", "INF.PERS", "1p", "nós nos levantarmos"),
])
def test_generated_iberian_pronominals(db, lang, lemma, tense, person, expected):
    assert cell(db, lang, lemma, tense, person) == expected


def test_generated_iberian_nonfinite(db):
    assert cell(db, "es", "levantarse", "GER") == "levantándose"
    assert cell(db, "es", "levantarse", "PRF.GER") == "habiéndose levantado"
    assert cell(db, "pt", "levantar-se", "INF") == "levantar-se"
    assert cell(db, "pt", "levantar-se", "PRF.INF") == "ter-se levantado"


@pytest.mark.parametrize("form,clitic,drop,expected", [
    ("levanta", "te", 0, "levántate"), ("pon", "te", 0, "ponte"), ("vamos", "nos", 1, "vámonos"),
    ("vestid", "os", 1, "vestíos"), ("levantando", "se", 0, "levantándose"),
    ("levantar", "se", 0, "levantarse"), ("ríe", "te", 0, "ríete"),
])
def test_spanish_enclitic_stress(form, clitic, drop, expected):
    from conj.pronominal import es_enclitic
    assert es_enclitic(form, clitic, drop) == expected


def test_search_offers_generated_pronominals(db):
    assert search(db, "levantarse", "es")[0].lemma == "levantarse"
    assert search(db, "levantar-se")[0].lemma == "levantar-se"
    assert search(db, "levantarse", "pt")[0].lemma == "levantar-se"  # hyphen optional with pt


@pytest.mark.parametrize("left", ["h", "left", "ctrl+h"])
def test_h_l_switch_panes_and_j_follows_focus(db, left):
    import asyncio

    from textual.widgets import OptionList

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db, query="parl")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape")  # leave the search box: paradigm has focus
            await pilot.pause()
            results = app.query_one("#results", OptionList)
            await pilot.press(left)
            await pilot.pause()
            assert app.focused is results
            first = app.current
            await pilot.press("j")
            await pilot.pause()
            assert results.highlighted == 1 and app.current != first  # paradigm follows the list
            await pilot.press("l")  # plain l stays in the results; only Ctrl-l leaves
            await pilot.pause()
            assert app.focused is results
            await pilot.press("ctrl+l")
            await pilot.pause()
            assert app.focused is app.query_one("#main")

    asyncio.run(run())


def test_digits_switch_language_even_while_typing(db):
    import asyncio

    from textual.widgets import Input

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db)
        async with app.run_test() as pilot:
            await pilot.press("p", "a", "r", "l", "4")
            await pilot.pause(0.3)
            assert app.lang == "pt"
            assert app.query_one("#search", Input).value == "parl"  # the digit was not typed
            await pilot.press("escape", "0")  # 0 = all (6 is German)
            await pilot.pause()
            assert app.lang is None

    asyncio.run(run())


def test_question_mark_toggles_home_page(db):
    import asyncio

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db, query="parler")
        async with app.run_test() as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape")
            welcome, paradigm = app.query_one("#welcome"), app.query_one("#paradigm")
            assert paradigm.display and not welcome.display
            await pilot.press("question_mark")
            await pilot.pause()
            assert welcome.display and not paradigm.display
            await pilot.press("question_mark")
            await pilot.pause()
            assert paradigm.display and not welcome.display

    asyncio.run(run())



@pytest.mark.parametrize("keys,quits", [
    (("q", "y"), True), (("q", "enter"), True), (("q", "q"), True),
    (("q", "n"), False), (("q", "escape"), False),
])
def test_q_asks_for_confirmation(db, keys, quits):
    import asyncio

    from conj.tui.app import ConjApp, QuitScreen

    async def run():
        app = ConjApp(db, query="parler")
        async with app.run_test() as pilot:
            await pilot.pause(0.3)
            await pilot.press("escape", keys[0])
            await pilot.pause()
            assert isinstance(app.screen, QuitScreen)
            await pilot.press("j")  # app keys are inert while the dialog is up
            await pilot.pause()
            assert isinstance(app.screen, QuitScreen)
            await pilot.press(keys[1])
            await pilot.pause()
            assert app.is_running is not quits
            if not quits:
                assert not isinstance(app.screen, QuitScreen)

    asyncio.run(run())


# ------------------------------------------------------------------ --json (Neovim plugin)
def run_json(capsys, *argv):
    import json
    from conj.cli import main
    main(["--json", *argv])
    return json.loads(capsys.readouterr().out)


def test_json_inflected_form(capsys):
    d = run_json(capsys, "fr", "parlons")
    assert d["found"] and d["lemma"] == "parler" and d["lang"] == "fr"
    assert ["IND.PRS", "1p"] in d["matches"]
    tense = d["sections"][0]["tenses"][0]
    assert tense["key"] == "IND.PRS" and tense["cells"][3] == {"person": "1p", "pron": "nous ",
                                                               "form": "parlons"}


def test_json_english_past(capsys):
    d = run_json(capsys, "went")
    assert d["lemma"] == "go" and ["IND.PST", "3s"] in d["matches"]


@pytest.mark.parametrize("word", ["xyzzy", "parl", "maison"])
def test_json_rejects_non_verbs_prefixes_and_typos(capsys, word):
    assert run_json(capsys, "fr", word) == {"found": False, "query": word}


def test_json_lists_every_candidate(capsys):
    d = run_json(capsys, "es", "fui")
    lemmas = [c["lemma"] for c in d["candidates"]]
    assert lemmas[0] == d["lemma"] == "ser" and "ir" in lemmas
    ir = d["candidates"][lemmas.index("ir")]
    assert ["IND.PST", "1s"] in ir["matches"] and ir["sections"]


def test_json_prefer_ranks_without_restricting(capsys):
    d = run_json(capsys, "--prefer", "fr", "fui")
    langs = [c["lang"] for c in d["candidates"]]
    assert d["lemma"] == "fuir" and d["lang"] == "fr"
    assert "es" in langs  # ser / ir still reachable


@pytest.mark.parametrize("close,kept", [("enter", True), ("escape", False)])
def test_theme_picker_previews_and_esc_restores(db, close, kept):
    import asyncio
    from conj.tui.app import THEME, ConjApp

    async def run():
        app = ConjApp(db)
        async with app.run_test() as pilot:
            await pilot.press("ctrl+p", "enter")  # Menu → Theme (the first item)
            await pilot.pause(0.3)
            await pilot.press("down", "down")
            await pilot.pause(0.3)
            previewed = app.theme
            assert previewed != THEME  # changed while browsing, before Enter
            await pilot.press(close)
            await pilot.pause(0.3)
            assert app.theme == (previewed if kept else THEME)

    asyncio.run(run())


def _footer(app) -> list[str]:
    return [k.description for k in app.query("FooterKey")]


@pytest.mark.parametrize("installed", [True, False])
def test_define_opens_lexis_on_the_verb(db, monkeypatch, installed):
    import asyncio
    import contextlib

    from conj import link
    from conj.tui.app import ConjApp

    calls = []
    monkeypatch.setattr(link, "lexis_command", lambda: "/bin/lexis" if installed else None)
    monkeypatch.setattr(link, "run_lexis", lambda lang, lemma: calls.append((lang, lemma)))
    monkeypatch.delenv(link.FROM_LEXIS, raising=False)

    async def run():
        app = ConjApp(db, query="fr:parlons")
        app.suspend = contextlib.nullcontext  # the test driver can't suspend
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape", "D")
            await pilot.pause()
            assert ("Define" in _footer(app)) == installed
    asyncio.run(run())
    assert calls == ([("fr", "parler")] if installed else [])


def test_opened_from_lexis_starts_in_the_paradigm(db, monkeypatch):
    import asyncio

    from conj import link
    from conj.tui.app import ConjApp

    monkeypatch.setenv(link.FROM_LEXIS, "fr:parler")

    async def run():
        app = ConjApp(db, query="fr:parlons")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            assert app.focused is app.query_one("#main")  # so D goes back, not into the search box
    asyncio.run(run())


def test_define_returns_to_lexis_when_opened_from_it(db, monkeypatch):
    import asyncio

    from conj import link
    from conj.tui.app import ConjApp

    monkeypatch.setattr(link, "lexis_command", lambda: "/bin/lexis")
    monkeypatch.setattr(link, "run_lexis", lambda *a: pytest.fail("should exit, not nest"))
    monkeypatch.setenv(link.FROM_LEXIS, "fr:parler")

    async def run():
        app = ConjApp(db, query="fr:parlons")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            await pilot.press("D")  # no Esc: focus already left the search box
            await pilot.pause()
        return app
    assert not asyncio.run(run()).is_running


@pytest.mark.parametrize("query,dual", [("it:correre", True), ("es:hablar", False)])
def test_aux_key_shown_only_for_dual_auxiliary_verbs(db, query, dual):
    import asyncio

    from conj.tui.app import ConjApp

    async def run():
        app = ConjApp(db, query=query)
        async with app.run_test(size=(80, 30)) as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape")
            await pilot.pause()
            assert ("Aux" in _footer(app)) == dual
            assert max(k.region.right for k in app.query("FooterKey")) <= 80  # nothing cut off
    asyncio.run(run())


def test_cyrillic_layout_keys_act_as_latin(db, monkeypatch):
    """With a Russian ЙЦУКЕН layout, о is j, р is h, з is p, й is q (vim's langmap)."""
    import asyncio

    from textual.widgets import Input, OptionList

    from conj.tui import layout
    from conj.tui.app import ConjApp, QuitScreen

    # The real table comes from the Mac's enabled layouts: pin it for the test.
    monkeypatch.setattr(layout, "table", lambda: {**layout.FALLBACK, ".": "/"})

    async def run():
        app = ConjApp(db, query="ru:говорить")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.4)
            await pilot.press("escape")
            await pilot.pause()
            await pilot.press("р")  # р = h: to the results list
            await pilot.pause()
            results = app.query_one("#results", OptionList)
            assert app.focused is results
            await pilot.press("о")  # о = j
            await pilot.pause()
            assert results.highlighted == 1
            await pilot.press("л")  # л = k: back to говорить
            await pilot.pause()
            assert results.highlighted == 0
            await pilot.press("д")  # д = l: to the paradigm
            await pilot.pause()
            await pilot.press("з")  # з = p: the aspect partner
            await pilot.pause()
            assert app.conj.verb.lemma in ("сказать", "поговорить")
            await pilot.press("full_stop")  # "." sits where "/" is: back to search
            await pilot.pause()
            box = app.query_one("#search", Input)
            assert app.focused is box
            await pilot.press("п", "р", "о")  # typed text stays Cyrillic
            await pilot.pause()
            assert box.value.endswith("про")
            await pilot.press("escape")
            await pilot.pause()
            await pilot.press("й")  # й = q: the quit dialog
            await pilot.pause()
            assert isinstance(app.screen, QuitScreen)
            await pilot.press("т")  # т = n: stay
            await pilot.pause()
            assert not isinstance(app.screen, QuitScreen)
    asyncio.run(run())


def test_phonetic_layout_maps_by_position(monkeypatch):
    """Russian – Phonetic puts й on j and ч on h: the table follows the layout, not ЙЦУКЕН."""
    from textual import events

    from conj.tui import layout

    monkeypatch.setattr(layout, "table", lambda: {"й": "j", "к": "k", "ч": "h", "Г": "G"})
    assert layout.latin(events.Key("й", "й")).key == "j"
    assert layout.latin(events.Key("Г", "Г")).key == "G"
    assert layout.latin(events.Key("x", "x")) is None  # Latin keys pass through
    assert layout._non_latin_letter("й") and not layout._non_latin_letter("é")


def test_ctrl_with_cyrillic_layout_is_translated_even_while_typing(monkeypatch):
    """Ghostty (kitty protocol) sends Ctrl + ч as "ctrl+ч" with no character."""
    from textual import events

    from conj.tui import layout

    monkeypatch.setattr(layout, "table", lambda: {"ч": "h", "л": "l", "я": "q", "й": "j"})
    assert layout.latin(events.Key("ctrl+ч", None), plain=False).key == "ctrl+h"
    assert layout.latin(events.Key("ctrl+л", None)).key == "ctrl+l"
    assert layout.latin(events.Key("й", "й"), plain=False) is None  # typing: text stays
    assert layout.latin(events.Key("ctrl+x", None)) is None


def test_ctrl_p_menu_keys_stay_in_the_menu(db):
    import asyncio
    from conj.tui.app import ConjApp
    from conj.tui.menu import MenuScreen

    async def run():
        app = ConjApp(db)
        async with app.run_test() as pilot:
            await pilot.press("ctrl+p")
            await pilot.pause()
            assert isinstance(app.screen, MenuScreen)
            assert [i.label for i in app.screen.items] == ["Theme", "Sidebar", "Help", "Quit"]
            await pilot.press("c", "1")  # app keys do nothing while the menu is up
            assert isinstance(app.screen, MenuScreen)
            await pilot.press("escape")
            assert not isinstance(app.screen, MenuScreen)

    asyncio.run(run())


def test_footer_lets_go_of_its_old_keys(db):
    """Textual's own Footer keeps every key it ever showed (tui/footer.py)."""
    import asyncio
    import gc

    from conj.tui.app import ConjApp

    def alive():
        gc.collect()
        return sum(type(o).__name__ == "FooterKey" for o in gc.get_objects())

    async def run():
        app = ConjApp(db, query="fr:parler")
        async with app.run_test() as pilot:
            await pilot.pause(0.3)
            await pilot.press("escape")
            await pilot.pause()
            before = alive()
            for _ in range(20):
                app.refresh_bindings()
                await pilot.pause(0.05)
            assert 0 < alive() <= before + len(app.query("FooterKey"))

    asyncio.run(run())


def test_old_paradigms_are_let_go(db):
    """Textual keeps the drawn lines of the last 1024 widgets, gone or not (tui/footer.py)."""
    import asyncio
    import gc

    from conj.tui.app import ConjApp

    def drawn():
        gc.collect()
        return sum(type(o).__name__ == "StylesCache" for o in gc.get_objects())

    async def run():
        app = ConjApp(db)
        async with app.run_test(size=(120, 40)) as pilot:
            async def look_up(*verbs):
                for verb in verbs:
                    app.query_one("#search").value = f"fr:{verb}"
                    await pilot.pause(0.2)
                    await app.workers.wait_for_complete()
                    await pilot.pause()
            await look_up("parler", "finir")
            before = drawn()
            await look_up("aller", "avoir", "tenir", "venir", "voir", "faire", "parler", "finir")
            assert drawn() < before + 60  # about 20 per verb, so 160 more if all were kept

    asyncio.run(run())


def test_lemma_index_is_what_the_database_says(db):
    sql = "SELECT key, lemma, lang, score, id FROM lemma"
    index = db.lemma_index()
    assert list(index) == list(db.con.execute(sql))
    assert index[5] == list(index)[5] and len(index) == len(index.keys)
    assert list(db.lemma_index("fr")) == list(db.con.execute(sql + " WHERE lang='fr'"))


def test_copies_started_together_can_all_unpack_the_database(tmp_path):
    import gzip
    import subprocess
    import sys

    gz, target = tmp_path / "db.gz", tmp_path / "cache" / "conj-new.sqlite"
    data = bytes(range(256)) * 20_000
    gz.write_bytes(gzip.compress(data))
    target.parent.mkdir()
    (target.parent / "conj-old.sqlite").write_text("old")
    code = ("import sys; from pathlib import Path; from conj.db import _unpack\n"
            "for _ in range(20): _unpack(Path(sys.argv[1]), Path(sys.argv[2]))")
    copies = [subprocess.Popen([sys.executable, "-c", code, gz, target], stderr=subprocess.PIPE)
              for _ in range(4)]
    assert [c.communicate()[1] for c in copies] == [b""] * 4
    assert target.read_bytes() == data
    assert [p.name for p in target.parent.iterdir()] == ["conj-new.sqlite"]
