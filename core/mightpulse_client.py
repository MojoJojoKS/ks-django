from datetime import date, timedelta
import json
import urllib.error
import urllib.parse
import urllib.request


class MightPulseError(Exception):
    """Erreur retournée par l'API MightPulse."""

    def __init__(self, message: str, status_code: int = 0, retry_after: int = 0):
        super().__init__(message)
        self.status_code = status_code
        self.retry_after = retry_after


class MightPulseClient:
    BASE_URL = "https://api.mightpulse.com/v1"

    def __init__(self, api_key: str):
        self.api_key = api_key.strip()
        if not self.api_key:
            raise MightPulseError("Clé API MightPulse manquante.")

    def _get(
        self, endpoint: str, params: dict | None = None, timeout: int = 45
    ) -> dict:
        url = f"{self.BASE_URL}{endpoint}"
        if params:
            query_str = urllib.parse.urlencode(
                {k: v for k, v in params.items() if v is not None}
            )
            if query_str:
                url = f"{url}?{query_str}"

        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json",
                "User-Agent": "KingTrack-Django/1.0",
            },
            method="GET",
        )

        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            retry_after = int(e.headers.get("Retry-After", 0) or 0)
            corps = e.read().decode("utf-8", errors="ignore")
            try:
                err_json = json.loads(corps)
                msg = err_json.get("error") or err_json.get("message") or corps
            except json.JSONDecodeError:
                msg = corps or str(e)

            if e.code == 401:
                raise MightPulseError("Clé API invalide ou expirée (401).", 401)
            if e.code == 403:
                raise MightPulseError(
                    "Abonnement Mighty requis pour cet endpoint (403).", 403
                )
            if e.code == 429:
                raise MightPulseError(
                    f"Limite de requêtes atteinte. Réessayez dans {retry_after}s.",
                    429,
                    retry_after,
                )
            raise MightPulseError(f"Erreur API ({e.code}) : {msg}", e.code, retry_after)
        except urllib.error.URLError as e:
            raise MightPulseError(
                f"Impossible de joindre ://mightpulse.com : {e.reason}"
            )

    def verifier_quota(self) -> dict:
        """Retourne l'utilisation minute/jour sans consommer de quota (/v1/usage)."""
        return self._get("/usage", timeout=15)

    def get_kingdom_info(self, kid: int, tag_secours: str = "") -> dict:
        """
        Récupère l'âge exact du serveur (age_days, opened_on) via /v1/kingdoms/{kid}.
        Si le royaume renvoie 404 (serveur récent), vérifie l'alliance via /v1/alliances/{kid}/{tag}.
        """
        try:
            data = self._get(f"/kingdoms/{kid}")
            age_days = int(data.get("kingdom").get("age_days") or 1)
            opened_str = str(data.get("kingdom").get("opened_on") or "")[:10]
            try:
                date_ouverture = date.fromisoformat(opened_str)
            except ValueError:
                date_ouverture = date.today() - timedelta(days=max(0, age_days - 1))

            return {
                "kid": kid,
                "name": data.get("name") or f"Kingdom #{kid}",
                "age_days": age_days,
                "date_ouverture": date_ouverture,
                "power": int(data.get("power") or 0),
                "active_players": int(data.get("active_players") or 0),
                "source": "kingdom",
            }
        except MightPulseError as e:
            if e.status_code != 404 or not tag_secours.strip():
                raise

            # Repli sur l'alliance (ex: /v1/alliances/2236/CNW?include=info)
            tag_propre = tag_secours.strip()
            data_ally = self._get(
                f"/alliances/{kid}/{urllib.parse.quote(tag_propre)}",
                params={"include": "info", "wait": 15},
                timeout=30,
            )
            ally = data_ally.get("alliance", {})
            if not ally:
                raise MightPulseError(
                    f"Ni le Royaume #{kid} ni l'alliance [{tag_propre}] n'ont encore été indexés par MightPulse.",
                    404,
                )

            return {
                "kid": kid,
                "name": f"Kingdom #{kid} · [{ally.get('abbr', tag_propre)}] {ally.get('name', '')}".strip(),
                "age_days": None,
                "date_ouverture": None,
                "power": int(ally.get("power") or 0),
                "active_players": int(ally.get("count") or 0),
                "source": "alliance",
            }

    def get_alliance_roster(
        self, kid: int, tag: str, complet: bool = False, wait: int = 20
    ) -> dict:
        """
        Synchronise tout le roster d'une alliance en 1 appel.
        - complet=False -> include=info,members_base (nom, puissance, TC, grade, kills)
        - complet=True  -> include=info,members_full (+ héros, widgets, hero gear, gov gear)
        """
        section_membres = "members_full" if complet else "members_base"
        data = self._get(
            f"/alliances/{kid}/{urllib.parse.quote(tag.strip())}",
            params={"include": f"info,{section_membres}", "wait": wait},
            timeout=max(30, wait + 15),
        )
        return {
            "alliance": data.get("alliance", {}),
            "members": data.get("members", []),
            "fresh": bool(data.get("fresh", True)),
            "retry_after": int(data.get("retry_after") or 0),
        }

    def get_alliance_adverse_espionnage(self, kid: int, tag_ennemi: str) -> dict:
        """Récupère l'effectif et la puissance des joueurs d'une alliance adverse (Championship / Guerre)."""
        return self.get_alliance_roster(kid=kid, tag=tag_ennemi, complet=False, wait=15)

    def get_kingdom_events(self, kid: int) -> list[dict]:
        """Récupère le calendrier officiel des événements du royaume (nécessite une clé Mighty)."""
        data = self._get(f"/kingdoms/{kid}/events")
        evenements = []
        for cat in data.get("categories", []):
            for ev in cat.get("events", []):
                evenements.append(
                    {
                        "name": ev.get("name", ""),
                        "category": ev.get("category", cat.get("name", "")),
                        "when": ev.get("when", ""),
                        "begin_ts": int(ev.get("begin_ts") or 0),
                        "end_ts": int(ev.get("end_ts") or 0),
                    }
                )
        return evenements

    def get_kvk_live(self, kid: int) -> dict:
        """Récupère l'adversaire KvK et les scores en direct des 5 jours de préparation (Mighty)."""
        matchup = self._get(f"/kingdoms/{kid}/kvk")
        try:
            scores = self._get(f"/kingdoms/{kid}/kvk/scores")
        except MightPulseError as e:
            if e.status_code == 404:
                scores = {"score": 0, "opponent_score": 0, "days": []}
            else:
                raise
        return {
            "season": matchup.get("season"),
            "stage": matchup.get("stage"),
            "opponent": matchup.get("opponent"),
            "score": int(scores.get("score") or 0),
            "opponent_score": int(scores.get("opponent_score") or 0),
            "days": scores.get("days", []),
        }

    def get_9_piliers_joueur(
        self, governor_id: int | str, kid: int | None = None, wait: int = 20
    ) -> dict:
        """
        Récupère le profil complet du joueur depuis MightPulse (puissance totale, héros,
        équipement héros, équipement gouverneur et classements Top 100 s'il y figure).
        """
        data = self._get(
            f"/players/{urllib.parse.quote(str(governor_id).strip())}",
            params={"include": "base,heroes,ranks,gov_gear", "wait": wait},
            timeout=max(30, wait + 15),
        )
        player = data.get("player", {})
        ranks = data.get("ranks", {})
        heroes = data.get("heroes", [])
        gov_gear = data.get("gov_gear", {})

        # Extraction depuis les leaderboards Top 100 du joueur (si présent)
        lb_map = {
            str(item.get("name", "")).lower(): int(item.get("value") or 0)
            for item in ranks.get("leaderboards", [])
        }

        def _chercher_lb(*mots_cles: str) -> int:
            for nom_lb, val in lb_map.items():
                if any(mc in nom_lb for mc in mots_cles):
                    return val
            return 0

        # Calcul direct depuis les données détaillées des héros et du Governor Gear
        hero_total_calc = sum(int(h.get("power") or 0) for h in heroes)
        hero_gear_calc = sum(
            int(g.get("enhancement_level") or 0) * 1500
            + int(g.get("refine_level") or 0) * 5000
            for h in heroes
            for g in h.get("gear", [])
        )
        gov_gear_calc = sum(
            int(it.get("score") or 0) for it in gov_gear.get("items", [])
        )

        piliers_joueur = {
            "master_power": _chercher_lb("master"),
            "pet_power": _chercher_lb("pet"),
            "hero_gear_power": _chercher_lb("hero_equip", "hero gear")
            or hero_gear_calc,
            "building_power": _chercher_lb("building"),
            "hero_power": _chercher_lb("hero_total", "hero power") or hero_total_calc,
            "tech_power": _chercher_lb("research", "science", "tech"),
            "governor_gear": _chercher_lb("gov_gear", "lord_equip") or gov_gear_calc,
            "governor_charm": _chercher_lb("gov_charm", "lord_gem"),
            "troop_power": _chercher_lb("troop"),
        }

        return {
            "puissance_totale": int(player.get("power") or 0),
            "niveau_tc": int(player.get("town_center_level") or 0),
            "kills": int(player.get("kills") or 0),
            "heroes": heroes,
            "gov_gear": gov_gear,
            "piliers": piliers_joueur,
            "fresh": bool(data.get("fresh", True)),
        }


def obtenir_client_mightpulse(
    user=None, usage: str = "personnel"
) -> tuple[MightPulseClient, str]:
    """
    Sélectionne la clé API optimale :
    - usage='personnel' : utilise la clé personnelle du membre en priorité, sinon repli sur la clé serveur.
    - usage='alliance'  : utilise exclusivement la clé du serveur (ConfigurationServeur).
    Retourne (client, source_cle).
    """
    from apps.alliance.models import ConfigurationServeur

    if usage == "personnel" and user is not None:
        cle_perso = str(getattr(user, "mightpulse_api_key", "") or "").strip()
        if cle_perso:
            return MightPulseClient(cle_perso), "Clé personnelle"

    config = ConfigurationServeur.objects.first()
    cle_serveur = str(getattr(config, "mightpulse_api_key", "") or "").strip()
    if cle_serveur:
        return MightPulseClient(cle_serveur), "Clé serveur"

    raise MightPulseError(
        "Aucune clé API MightPulse disponible. Renseignez votre clé personnelle dans votre Profil "
        "ou demandez à un administrateur de configurer la clé serveur."
    )
