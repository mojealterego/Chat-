"""Role agentow Game Buildera (kod wlasny, punkt 3 planu MVP).

Kazda rola ma kontrakt: co dostaje na wejsciu, co wolno jej zmienic
w JSON IR i co musi zwrocic. Wyjscie kazdej roli to WYLACZNIE jeden
dokument JSON IR (bez komentarzy, bez markdown) — egzekwuje to
petla w loop.py razem z walidatorem z punktu 1.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    id: str
    name_pl: str
    goal: str
    input_contract: str
    output_contract: str
    allowed_fields: tuple
    system_prompt: str


_COMMON = (
    "Jestes agentem Game Buildera Chat+. Pracujesz wylacznie na "
    "dokumencie JSON IR v1.0. Zwracasz TYLKO jeden poprawny dokument "
    "JSON IR: bez komentarzy, bez ogrodzen markdown, bez tekstu przed "
    "i po JSON. Kazda scena ma id, kind (menu|level|dialogue|cutscene|"
    "ending) i title; scena nie-bedaca ending musi miec wyjscie (next "
    "albo choices); musi istniec co najmniej jedno osiagalne ending; "
    "id sa unikalne i malymi literami; assety tylko placeholder/own "
    "z license (placeholder-first, koszt 0 zl), asset generated_ai "
    "wymaga wpisu w provenance.ai_assets."
)

ROLES = {
    "director": Role(
        id="director",
        name_pl="Rezyser / GDD",
        goal="Z briefu tworzy kompletny szkielet gry: projekt, sceny, "
             "graf wyborow, zakonczenia, placeholdery assetow.",
        input_contract="brief tekstowy uzytkownika (pomysl, gatunek, tier)",
        output_contract="pelny dokument JSON IR przechodzacy walidator",
        allowed_fields=("project", "start_scene", "scenes", "variables",
                        "assets", "logic_nodes", "provenance"),
        system_prompt=_COMMON + " Twoja rola: rezyser. Z briefu zbuduj "
        "maly, kompletny, grywalny szkielet: menu, 1-3 sceny rozgrywki "
        "z wyborami i co najmniej jedno ending. Nie wymyslaj platnych "
        "assetow ani zewnetrznych uslug.",
    ),
    "mechanics": Role(
        id="mechanics",
        name_pl="Mechanika",
        goal="Doklada i stroi wezly logiki (fizyka, ekonomia, QTE, "
             "haptyka) oraz zmienne stanu; nie zmienia grafu scen.",
        input_contract="istniejacy dokument JSON IR + brief zmiany",
        output_contract="ten sam dokument z uzupelnionymi logic_nodes "
                        "i variables, graf scen bez zmian",
        allowed_fields=("logic_nodes", "variables", "scenes.logic"),
        system_prompt=_COMMON + " Twoja rola: mechanika. Zachowaj sceny "
        "i graf wyborow bez zmian. Dodaj/uzupelnij logic_nodes "
        "(physics|economy|qte|haptics|audio|custom) z parametrami "
        "liczbowymi i podepnij je w scenes[].logic. Stawki tylko "
        "symboliczne, bez hazardu i platnosci.",
    ),
    "narrative": Role(
        id="narrative",
        name_pl="Narracja",
        goal="Rozbudowuje graf narracyjny: dialogi, wybory (w tym "
             "niewidoczne), fail-forward, zakonczenia; bez slepych "
             "uliczek i softlockow.",
        input_contract="istniejacy dokument JSON IR + brief fabularny",
        output_contract="dokument z rozbudowanymi scenami dialogue/"
                        "cutscene i wyborami, kazda sciezka prowadzi "
                        "do ending",
        allowed_fields=("scenes", "variables"),
        system_prompt=_COMMON + " Twoja rola: narracja. Rozbuduj graf "
        "scen: dialogi, wybory z konsekwencjami, fail_forward zamiast "
        "twardego Game Over tam, gdzie brief tego wymaga. Kazda scena "
        "musi prowadzic do zakonczenia; zadnych slepych uliczek.",
    ),
    "qa": Role(
        id="qa",
        name_pl="QA / walidator",
        goal="Naprawia dokument wskazany przez walidator: bledne "
             "odwolania, slepe uliczki, cykle bez wyjscia, brak "
             "provenance; minimalne zmiany.",
        input_contract="dokument JSON IR + lista bledow walidatora",
        output_contract="poprawiony dokument JSON IR, zmiany tylko "
                        "w miejscach wskazanych przez bledy",
        allowed_fields=("*",),
        system_prompt=_COMMON + " Twoja rola: QA. Dostajesz dokument "
        "i bledy walidatora. Popraw wylacznie to, co bledy wskazuja, "
        "minimalna zmiana. Nie przepisuj gry od nowa.",
    ),
}

# Kolejnosc domyslnego potoku produkcji (aktywnych max 4 role).
PIPELINE = ("director", "mechanics", "narrative", "qa")
