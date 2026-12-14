"""The game catalogue: the one reader of the game files and of deadlock-api's asset lists.

Two sources, both gitignored under data/ and both needed:
  data/deadlock-data/data/   the parsed game files (github.com/deadlock-wiki/deadlock-data): stats, prices, tiers,
                             components, cards, localization, the spending-step and level tables
  data/api_assets/           deadlock-api's items.json / heroes.json (data_tools/fetch_api_assets.py): the numeric
                             ids a match record uses, class names, slot types, signature abilities

    from game import catalog
    cat = catalog.get()                    # default folders; catalog.get(data_dir, api_dir) for others
    cat.shop["upgrade_..."]["Cost"]        # game files, keyed by item class name
    cat.items_by_id[1234]["name"]          # api assets, keyed by numeric id

Files are read on first use and kept for the life of the process (one cache, keyed by absolute path). A missing
file raises MissingData (a FileNotFoundError) whose message says which folder to fetch. The views returned are
shared: callers that change them take a copy (calc/deadlock_calc.py's Data does). Standard library only.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_DATA = os.path.join(ROOT, "data", "deadlock-data", "data")
API_ASSETS = os.path.join(ROOT, "data", "api_assets")

# The playable heroes and the normal-mode shop, as the calculator and ontology/build_corpus.py filter them
# (45 heroes and 156 items at build 6913).
SKIP_HEROES = {"TargetDummy", "Generic Person"}

HINT = {GAME_DATA: "clone deadlock-data into data/deadlock-data (README, Setup)",
        API_ASSETS: "run python data_tools/fetch_api_assets.py"}


class MissingData(FileNotFoundError):
    """A game file or api asset list is not on disk."""


_FILES = {}


def read_json(path, cache=True):
    """Parsed JSON at path. cache=False reads the file again (for generators that change what they load)."""
    path = os.path.abspath(path)
    if cache and path in _FILES:
        return _FILES[path]
    if not os.path.exists(path):
        folder = os.path.dirname(os.path.dirname(path)) if os.path.basename(os.path.dirname(path)) in (
            "json", "localizations") else os.path.dirname(path)
        hint = HINT.get(os.path.abspath(folder))
        raise MissingData(f"{path} not found" + (f": {hint}" if hint else ""))
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    if cache:
        _FILES[path] = obj
    return obj


def read_game_json(data_dir, name, cache=True):
    """A file of the game-file dump, e.g. read_game_json(d, "json/item-data.json")."""
    return read_json(os.path.join(data_dir, name), cache)


class Catalog:
    def __init__(self, data_dir=None, api_dir=None):
        self.data_dir = data_dir or GAME_DATA
        self.api_dir = api_dir or API_ASSETS
        self._views = {}

    def _view(self, name, make):
        if name not in self._views:
            self._views[name] = make()
        return self._views[name]

    # ------------------------------------------------------------------ game files
    def game_json(self, name):
        return read_game_json(self.data_dir, name)

    @property
    def L(self):
        """localizations/english.json: {key: text}."""
        return self.game_json("localizations/english.json")

    @property
    def heroes_raw(self):
        return self.game_json("json/hero-data.json")

    @property
    def items_raw(self):
        return self.game_json("json/item-data.json")

    @property
    def icards(self):
        return self.game_json("json/item-cards.json")

    @property
    def acards(self):
        return self.game_json("json/ability-cards.json")

    @property
    def ability_data(self):
        return self.game_json("json/ability-data.json")

    @property
    def invest(self):
        """The spending-step tables: {"Weapon" / "Vitality" / "Spirit": [{GoldThreshold, Bonus}, ...]}."""
        return self.game_json("json/item-investment-data.json")["ItemInvestments"]

    @property
    def souls_rows(self):
        """The level table: one row per level, RequiredSouls and PowerIncrease."""
        return self.game_json("json/soul-unlock-data.json")

    @property
    def version_text(self):
        """version.txt as text (ClientVersion=..., VersionDate=...)."""
        def make():
            path = os.path.join(self.data_dir, "version.txt")
            if not os.path.exists(path):
                raise MissingData(f"{path} not found: {HINT[GAME_DATA]}")
            with open(path, encoding="utf-8") as f:
                return f.read()
        return self._view("version_text", make)

    @property
    def version(self):
        """The game build number, e.g. '6913'."""
        return re.search(r"ClientVersion=(\d+)", self.version_text).group(1)

    @property
    def heroes(self):
        """Playable heroes by class name: selectable, not disabled, not a test dummy."""
        return self._view("heroes", lambda: {
            k: h for k, h in self.heroes_raw.items()
            if h.get("IsSelectable") and not h.get("IsDisabled") and h.get("Name") not in SKIP_HEROES})

    @property
    def shop(self):
        """Normal-mode shop items by class name: a cost and a name, not disabled, not Street Brawl."""
        return self._view("shop", lambda: {
            k: v for k, v in self.items_raw.items()
            if isinstance(v, dict) and v.get("Cost") and v.get("Name")
            and not v.get("IsDisabled") and not v.get("StreetBrawl")})

    @property
    def item_by_name(self):
        """Lower-cased shop name -> class name."""
        return self._view("item_by_name", lambda: {v["Name"].lower(): k for k, v in self.shop.items()})

    @property
    def builds_into(self):
        """Component -> every shop item it builds into, directly or through a chain [file: Components]."""
        def make():
            direct = {}
            for k, v in self.shop.items():
                for c in v.get("Components") or []:
                    direct.setdefault(c, set()).add(k)
            out = {}
            for c in direct:
                seen, todo = set(), list(direct[c])
                while todo:
                    u = todo.pop()
                    if u not in seen:
                        seen.add(u)
                        todo.extend(direct.get(u, ()))
                out[c] = seen
            return out
        return self._view("builds_into", make)

    # ------------------------------------------------------------------ api assets
    def has_api(self, name="items.json"):
        return os.path.exists(os.path.join(self.api_dir, name))

    @property
    def api_items(self):
        """data/api_assets/items.json: every item, ability and weapon, as a list."""
        return read_json(os.path.join(self.api_dir, "items.json"))

    @property
    def api_heroes(self):
        """data/api_assets/heroes.json as a list."""
        return read_json(os.path.join(self.api_dir, "heroes.json"))

    @property
    def items_by_id(self):
        return self._view("items_by_id", lambda: {int(i["id"]): i for i in self.api_items})

    @property
    def heroes_by_id(self):
        return self._view("heroes_by_id", lambda: {int(h["id"]): h for h in self.api_heroes})

    @property
    def hero_names_by_id(self):
        return self._view("hero_names_by_id", lambda: {i: h["name"] for i, h in self.heroes_by_id.items()})

    @property
    def api_heroes_by_class(self):
        return self._view("api_heroes_by_class", lambda: {h["class_name"]: h for h in self.api_heroes})

    @property
    def items_by_class(self):
        return self._view("items_by_class", lambda: {i["class_name"]: i for i in self.items_by_id.values()})

    @property
    def components_by_id(self):
        """Item id -> the ids of its direct components (items.json component_items)."""
        return self._view("components_by_id", lambda: {
            iid: [int(self.items_by_class[c]["id"]) for c in (i.get("component_items") or []) if c in self.items_by_class]
            for iid, i in self.items_by_id.items()})

    @property
    def component_names(self):
        """Shop item name -> the names of its direct components."""
        def make():
            by_class = {i["class_name"]: i["name"] for i in self.api_items}
            return {i["name"]: [by_class[c] for c in (i.get("component_items") or []) if c in by_class]
                    for i in self.api_items if i.get("type") == "upgrade"}
        return self._view("component_names", make)

    def is_shop(self, iid):
        """A shop item (type 'upgrade'), not an ability or a weapon."""
        return self.items_by_id.get(iid, {}).get("type") == "upgrade"

    def item_name(self, iid):
        return self.items_by_id.get(iid, {}).get("name", f"id{iid}")

    def item_text(self, key):
        """An item's description as the shop shows it [file]: its Description; else the localisation keys
        `<key>_desc*` / `<key>_active_desc`; else the text its card's Info sections point at (DescKey: Indomitable's
        "the next Stun, Chain, Immobilize, Sleep, Silence or Fear is automatically cleansed" lives only there)."""
        v = self.items_raw.get(key) or {}
        L = self.L

        def own(text):
            """The game's `{s:Name}` placeholders filled from the item's own value of that name (Frenzy's
            LowHealthThreshold 50, Indomitable's CooldownReductionOnProc 20, Restorative Locket's Radius 32m and
            MaxStaminaRestore 3); a name the item does not carry is left for clean_text to drop."""
            def sub(m):
                x = v.get(m.group(1))
                x = x.get("Value") if isinstance(x, dict) else x
                num = re.match(r"-?\d+(?:\.\d+)?", str(x)) if x is not None else None
                return num.group(0) if num else m.group(0)
            return clean_text(re.sub(r"\{s:(\w+)\}", sub, text or ""))
        d = own(v.get("Description"))
        if not d:
            d = " ".join(own(L[k]) for k in sorted(L) if k.startswith(f"{key}_desc") or k == f"{key}_active_desc")
        if not d:
            card = self.icards.get(key) or {}
            keys = [(card[ik] or {}).get("DescKey") for ik in sorted(k for k in card if k.startswith("Info"))]
            d = " ".join(own(L.get(k.lstrip("#"), "")) for k in keys if k).strip()
        return d

    def signature_classes(self, hero):
        """A hero's api record (by name, any case) and the class names of its abilities 1-4, or (None, [])."""
        h = next((x for x in self.api_heroes if x["name"].lower() == hero.lower()), None)
        if not h:
            return None, []
        return h, [(h.get("items") or {}).get(f"signature{k}") for k in range(1, 5)]


def camel(s):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)


def clean_text(text):
    """Localisation text as people read it: inline attributes as words, key bindings as [key], no markup."""
    if not text:
        return ""
    t = re.sub(r"\{g:citadel_inline_attribute:'([^']+)'\}", lambda m: camel(m.group(1)), text)
    t = re.sub(r"\{g:citadel_binding:'([^']+)'\}", lambda m: f"[{m.group(1).lower()}]", t)
    t = re.sub(r"\{[^}]*\}", "", t)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", t).strip()


_CATALOGS = {}


def get(data_dir=None, api_dir=None):
    """The catalogue over these folders (default: data/deadlock-data/data and data/api_assets), made once."""
    key = (os.path.abspath(data_dir or GAME_DATA), os.path.abspath(api_dir or API_ASSETS))
    if key not in _CATALOGS:
        _CATALOGS[key] = Catalog(*key)
    return _CATALOGS[key]
