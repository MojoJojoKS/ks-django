import math
import re


def parser_participants_texte(texte_brut: str) -> list[dict]:
    """
    Parse une liste libre saisie par un R4/R5 (ex: 'Kaelen - 68M' ou 'Lyra 42.5').
    """
    participants = []
    for ligne in (texte_brut or "").splitlines():
        propre = ligne.strip()
        if not propre:
            continue
        match = re.search(r"(\d+(?:[.,]\d+)?)\s*[mM]?\s*$", propre)
        if match:
            puissance = float(match.group(1).replace(",", "."))
            nom = propre[: match.start()].strip(" -:|•\t")
        else:
            puissance = 0.0
            nom = propre.strip(" -:|•\t")

        if nom:
            participants.append({
                "nom": nom,
                "puissance_m": round(puissance, 1),
                "source": "Liste R4/R5",
            })
    return participants


def generer_groupes_vikings(
    participants: list[dict],
    taille_groupe_cible: int = 4,
    rally_cap_hq: int = 1_200_000,
) -> dict:
    """
    Répartit les joueurs en groupes équilibrés (3 à 6 joueurs) via un tirage en serpentin
    et génère l'annonce prête à copier pour le chat d'alliance.
    """
    taille = max(3, min(6, int(taille_groupe_cible)))
    cap_par_joueur_hq = max(5_000, int(rally_cap_hq) // 15)

    # Déduplication par nom (insensible à la casse) et tri par puissance décroissante
    uniques = {}
    for p in participants:
        cle = p["nom"].strip().lower()
        if cle and cle not in uniques:
            uniques[cle] = {
                "nom": p["nom"].strip(),
                "puissance_m": float(p.get("puissance_m", 0.0)),
                "source": p.get("source", "KingTrack"),
            }

    liste_triee = sorted(uniques.values(), key=lambda x: x["puissance_m"], reverse=True)
    total_joueurs = len(liste_triee)

    if total_joueurs == 0:
        return {
            "groupes": [],
            "total_joueurs": 0,
            "cap_par_joueur_hq": cap_par_joueur_hq,
            "message_chat": "",
        }

    nb_groupes = max(1, math.ceil(total_joueurs / taille))
    groupes_bruts = [[] for _ in range(nb_groupes)]

    # Tirage en serpentin : 0..N-1 puis N-1..0 pour équilibrer les puissances
    for idx, joueur in enumerate(liste_triee):
        cycle = idx // nb_groupes
        pos = idx % nb_groupes
        g_idx = pos if (cycle % 2 == 0) else (nb_groupes - 1 - pos)
        groupes_bruts[g_idx].append(joueur)

    groupes_formates = []
    lignes_chat = [
        f"🪓 VIKING VENGEANCE — GROUPES DE RENFORTS (75% Inf / 25% Cav / 0% Arc)",
        f"🏛️ Vagues QG 10 & 20 : Max {cap_par_joueur_hq:,} troupes/joueur (15 slots)",
        "----------------------------------------",
    ]

    for i, membres in enumerate(groupes_bruts, 1):
        p_tot = round(sum(m["puissance_m"] for m in membres), 1)
        pilier = membres["nom"] if membres else "—"
        noms_liste = ", ".join(
            f"{m['nom']} ({m['puissance_m']:g}M)" if m["puissance_m"] > 0 else m["nom"]
            for m in membres
        )
        groupes_formates.append({
            "numero": i,
            "membres": membres,
            "effectif": len(membres),
            "puissance_totale_m": p_tot,
            "pilier": pilier,
        })
        lignes_chat.append(f"Groupe {i} : {noms_liste}")

    lignes_chat.append("----------------------------------------")
    lignes_chat.append("⏰ Pré-chargez 1h avant · Videz vos villes (gardez Archers chez vous) !")

    return {
        "groupes": groupes_formates,
        "total_joueurs": total_joueurs,
        "cap_par_joueur_hq": cap_par_joueur_hq,
        "message_chat": "\n".join(lignes_chat),
    }
