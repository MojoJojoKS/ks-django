from __future__ import annotations

import re
from collections import Counter

from PIL import Image, ImageFilter, ImageOps
import pytesseract

try:
    from rapidfuzz import fuzz, process as fuzz_process
except ImportError:
    fuzz = None
    fuzz_process = None
    import difflib


def number_to_int(value: str) -> int:
    digits = re.sub(r"[^0-9]", "", str(value or ""))
    return int(digits) if digits else 0


def preprocess_for_ocr(image: Image.Image, scale: int = 2) -> Image.Image:
    base = ImageOps.exif_transpose(image).convert("RGB")
    gray = ImageOps.grayscale(base)
    contrasted = ImageOps.autocontrast(gray)
    if scale != 1:
        return contrasted.resize(
            (contrasted.width * scale, contrasted.height * scale),
            Image.Resampling.LANCZOS,
        )
    return contrasted


def looks_like_bear_screenshot(image: Image.Image) -> bool:
    width, height = image.size
    crops = [
        image.crop(
            (
                int(width * 0.08),
                int(height * 0.08),
                int(width * 0.92),
                int(height * 0.24),
            )
        ),
        image.crop(
            (
                int(width * 0.08),
                int(height * 0.16),
                int(width * 0.92),
                int(height * 0.34),
            )
        ),
    ]
    patterns = [
        r"\btrap\s*[12]\b",
        r"\bdamage\s+ranking\b",
        r"\bpersonal\s+damage\s+rewards?\b",
        r"\bdamage\s+points\b",
        r"\bpi[eè]ge\s*[12]\b",
        r"\bclassement\s+des\s+d[eé]g[aâ]ts\b",
    ]
    for crop in crops:
        processed = preprocess_for_ocr(crop, scale=2)
        text = pytesseract.image_to_string(processed, config="--psm 6").strip().lower()
        normalized = re.sub(r"\s+", " ", text)
        if any(re.search(pattern, normalized) for pattern in patterns):
            return True
    return False


def _trap_type_from_text(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text).strip()
    compact = re.sub(r"\s+", "", normalized)
    trap_prefix = r"(trap|jtrap|jirap|lirap|ilirap|llirap|irirap|pi[eè]ge)"

    if re.search(rf"{trap_prefix}[^A-Za-z0-9]{{0,4}}[2Zz]", compact, re.IGNORECASE):
        return "Trap 2"
    if re.search(rf"{trap_prefix}[^A-Za-z0-9]{{0,4}}[1Il!|]", compact, re.IGNORECASE):
        return "Trap 1"
    return "Unknown"


def _is_confident_trap_read(text: str, detected: str) -> bool:
    normalized = re.sub(r"\s+", " ", text).strip().lower()
    digit = "1" if detected == "Trap 1" else "2"
    return bool(re.search(rf"\b(trap|pi[eè]ge)\s*{digit}\b", normalized))


def _title_preprocessing_variants(image: Image.Image):
    base = preprocess_for_ocr(image, scale=3)
    yield base
    sharpened = base.filter(ImageFilter.SHARPEN)
    yield sharpened
    threshold = sharpened.point(lambda pixel: 255 if pixel > 170 else 0)
    yield threshold


def detect_trap_type(image: Image.Image) -> str:
    width, height = image.size
    crop_bands = [(0.08, 0.20), (0.10, 0.22), (0.12, 0.24), (0.18, 0.28)]
    votes = Counter()

    for top_ratio, bottom_ratio in crop_bands:
        title_crop = image.crop(
            (
                int(width * 0.08),
                int(height * top_ratio),
                int(width * 0.92),
                int(height * bottom_ratio),
            )
        )
        for processed in _title_preprocessing_variants(title_crop):
            text = pytesseract.image_to_string(processed, config="--psm 6").strip()
            detected = _trap_type_from_text(text)
            if detected != "Unknown":
                if _is_confident_trap_read(text, detected):
                    return detected
                votes[detected] += 1
                other = "Trap 1" if detected == "Trap 2" else "Trap 2"
                if votes[detected] >= 2 and votes[other] == 0:
                    return detected

    for trap_name, _ in votes.most_common(1):
        return trap_name
    return "Unknown"


def _extract_score(damage_line: str, user_line: str) -> int:
    score_pattern = r"(?:Dam|Dan|Darn|Poi|Pai|Pni|D[eé]g)\w*[:\s]*([0-9,.\s]+)"
    score_match = re.search(score_pattern, damage_line, re.IGNORECASE)
    if score_match:
        val = number_to_int(score_match.group(1).strip())
        if val > 0:
            return val

    for num_str in re.findall(r"[0-9,.]+", f"{damage_line} {user_line}"):
        clean_num = number_to_int(num_str)
        if clean_num > 100_000:
            return clean_num
    return 0


def _clean_user(user_line: str) -> str:
    text = str(user_line or "").strip()

    # 1. Si un tag d'alliance entre crochets/parenthèses est détecté n'importe où sur la ligne
    # (ex: "m [CNW]Me AmoR '1_", "*, [CNW]Ervion &", "f===tc: [1 [CNW] JmahuG i", "ICNW/ brokenstar28")
    tag_match = re.search(
        r"[\[\(\{I|l!]\s*[A-Za-z0-9]{2,5}\s*[\]\)\}/\\|l!]\s*(.+)",
        text,
    )
    if tag_match:
        user = tag_match.group(1).strip()
    else:
        nom_pattern = r"[|{\[\(]\s*[Nn0][Oo][Mm]\s*[|\])}]"
        nom_matches = list(re.finditer(nom_pattern, text, re.IGNORECASE))
        if nom_matches:
            user = text[nom_matches[-1].end() :].strip()
        else:
            nom_prefix_match = re.search(
                r"[Nn0][Oo][Mm][I|!|l|J]\s*(.*)", text, re.IGNORECASE
            )
            user = nom_prefix_match.group(1).strip() if nom_prefix_match else text

    # 2. Nettoyage des parasites en début de pseudo (chiffres isolés, ponctuation, symboles d'avatar)
    user = re.sub(
        r"^[0-9Il|!>»*©®#@$§=\-\+~`'\".,_:;\\/\(\)\{\}\[\]\s]+", "", user
    ).strip()

    # 3. Nettoyage des parasites en fin de ligne lus sur l'icône de récompense à droite
    # (ex: "'1_", "7 \ ,fl", "&", "G TI", "i", "A")
    user = re.sub(r"\s+['\"`.,:;\\/|!?\-_=+*~&#@§0-9A-Za-z]{1,4}$", "", user).strip()
    user = re.sub(r"['\"`.,:;\\/|!?\-_=+*~&#@§]+$", "", user).strip()
    user = re.sub(r"\s+", " ", user).strip()
    return user


def _normaliser_chaine(s: str) -> str:
    # Retire underscores, espaces multiples et caractères spéciaux pour comparer "Me AmoR" et "Me_AmoR"
    cleaned = re.sub(r"[_\-\s\xa0]+", " ", str(s or "").strip()).casefold()
    return cleaned


def fuzzy_match_joueur(ocr_name: str, candidats: list[tuple[int, str]]) -> int | None:
    """
    Associe le pseudo lu par OCR au joueur le plus proche du roster (ou alias).
    candidats : liste de tuples (joueur_id, nom_ou_alias)
    """
    cible = _normaliser_chaine(ocr_name)
    if not cible or not candidats:
        return None

    # 1. Correspondance exacte normalisée (ex: "me amor" == "me_amor")
    for j_id, nom in candidats:
        if _normaliser_chaine(nom) == cible:
            return j_id

    # 2. Correspondance floue (rapidfuzz ou difflib)
    if fuzz_process and fuzz:
        noms_norm = [_normaliser_chaine(nom) for _, nom in candidats]
        match = fuzz_process.extractOne(cible, noms_norm, scorer=fuzz.WRatio)
        if match:
            _, score, idx = match
            if score >= 68:
                j_id, _ = candidats[idx]
                return j_id
    else:
        meilleur_id = None
        meilleur_score = 0.0
        for j_id, nom in candidats:
            ratio = (
                difflib.SequenceMatcher(None, cible, _normaliser_chaine(nom)).ratio()
                * 100
            )
            if ratio > meilleur_score:
                meilleur_score = ratio
                meilleur_id = j_id
        if meilleur_score >= 68:
            return meilleur_id

    return None


def extract_bear_scores(image_path: str) -> dict:
    image = Image.open(image_path)
    if not looks_like_bear_screenshot(image):
        return {"trap": "Excluded", "scores": [], "excluded": True}

    width, height = image.size
    trap_type = detect_trap_type(image)

    ranking_area = image.crop((0, int(height * 0.25), width, int(height * 0.95)))
    processed = preprocess_for_ocr(ranking_area, scale=3)
    data = pytesseract.image_to_data(
        processed, config="--psm 6", output_type=pytesseract.Output.DICT
    )

    damage_anchors = []
    for index, text in enumerate(data["text"]):
        t = text.strip().lower()
        if ("damage" in t or "points" in t or "dégât" in t or "degat" in t) and int(
            data["conf"][index]
        ) > 20:
            damage_anchors.append(index)

    rows_indices = []
    if damage_anchors:
        damage_anchors.sort(key=lambda idx: data["top"][idx])
        first_anchor, *remaining_anchors = damage_anchors
        current_row = [first_anchor]
        anchor_top = data["top"][first_anchor]

        for index in remaining_anchors:
            if abs(data["top"][index] - anchor_top) < 60:
                current_row.append(index)
            else:
                rows_indices.append(current_row)
                current_row = [index]
                anchor_top = data["top"][index]
        rows_indices.append(current_row)

    results = []
    n_boxes = len(data["text"])
    for row_idx_list in rows_indices:
        avg_top = sum(data["top"][idx] for idx in row_idx_list) / len(row_idx_list)
        user_words = []
        damage_words = []

        for index in range(n_boxes):
            v_dist = data["top"][index] - avg_top
            if abs(v_dist) < 70:
                damage_words.append(
                    {"text": data["text"][index], "left": data["left"][index]}
                )
            elif -250 < v_dist < -40:
                user_words.append(
                    {
                        "text": data["text"][index],
                        "left": data["left"][index],
                        "top": data["top"][index],
                    }
                )

        user_words.sort(key=lambda item: (round(item["top"] / 30), item["left"]))
        damage_words.sort(key=lambda item: item["left"])

        user_line = " ".join(word["text"] for word in user_words)
        damage_line = " ".join(word["text"] for word in damage_words)
        score = _extract_score(damage_line, user_line)
        user = _clean_user(user_line)

        if not user or any(
            w in user.lower() for w in ("points", "damage", "rewards", "dégâts")
        ):
            continue
        if score <= 0:
            continue

        results.append({"username": user, "damage": score})

    return {"trap": trap_type, "scores": results, "excluded": False}
