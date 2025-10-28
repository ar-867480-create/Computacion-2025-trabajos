#!/usr/bin/env python3
"""
Flashcards con algoritmo SM-2 (repetición espaciada) - CLI simple
Requiere: Python 3.8+
Persistencia: flashcards.json en el mismo directorio

Funciones principales:
- Añadir tarjeta (pregunta/respuesta)
- Repasar tarjetas debidas (algoritmo SM-2)
- Listar tarjetas y estadísticas
- Editar / eliminar tarjetas básicas
"""

import json
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional

DATA_FILE = Path("flashcards.json")


def today() -> date:
    return date.today()


def load_data() -> Dict[str, Any]:
    if not DATA_FILE.exists():
        return {"cards": {}}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: Dict[str, Any]):
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


def make_card(question: str, answer: str) -> Dict[str, Any]:
    # Campos SM-2: repetition (n), interval (days), ease_factor (EF)
    return {
        "id": str(uuid.uuid4()),
        "question": question.strip(),
        "answer": answer.strip(),
        "repetition": 0,
        "interval": 0,
        "ease_factor": 2.5,
        "due": today().isoformat(),  # ISO date string
        "created": datetime.now().isoformat(),
        "last_review": None,
        "history": [],  # lista de revisiones: {"date","quality","interval","ef"}
    }


def add_card_cli(data: Dict[str, Any]):
    print("\nAñadir nueva tarjeta")
    q = input("Pregunta: ").strip()
    if not q:
        print("Pregunta vacía; cancelado.")
        return
    a = input("Respuesta: ").strip()
    card = make_card(q, a)
    data["cards"][card["id"]] = card
    save_data(data)
    print("Tarjeta añadida.\n")


def list_cards(data: Dict[str, Any]):
    cards = list(data["cards"].values())
    if not cards:
        print("\nNo hay tarjetas.\n")
        return
    print("\nTarjetas (breve):")
    for c in cards:
        print(f"- id: {c['id']}")
        print(f"  Q: {c['question']}")
        print(f"  A: {c['answer']}")
        print(f"  Repetición: {c['repetition']}, Intervalo: {c['interval']} días, EF: {c['ease_factor']:.2f}, Due: {c['due']}")
    print("")


def edit_card_cli(data: Dict[str, Any]):
    cid = input("Introduce el id de la tarjeta a editar: ").strip()
    if cid not in data["cards"]:
        print("Id no encontrado.")
        return
    c = data["cards"][cid]
    print(f"Pregunta actual: {c['question']}")
    nq = input("Nueva pregunta (enter = sin cambios): ").strip()
    if nq:
        c["question"] = nq
    print(f"Respuesta actual: {c['answer']}")
    na = input("Nueva respuesta (enter = sin cambios): ").strip()
    if na:
        c["answer"] = na
    save_data(data)
    print("Tarjeta actualizada.\n")


def delete_card_cli(data: Dict[str, Any]):
    cid = input("Introduce el id de la tarjeta a eliminar: ").strip()
    if cid not in data["cards"]:
        print("Id no encontrado.")
        return
    confirm = input("¿Seguro? Escribe 'si' para confirmar: ").strip().lower()
    if confirm == "si":
        del data["cards"][cid]
        save_data(data)
        print("Tarjeta eliminada.\n")
    else:
        print("Cancelado.\n")


def cards_due(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    result = []
    for c in data["cards"].values():
        due_date = datetime.fromisoformat(c["due"]).date()
        if due_date <= today():
            result.append(c)
    # ordenar por due y luego por repetición
    result.sort(key=lambda x: (x["due"], x["repetition"]))
    return result


def sm2_update(card: Dict[str, Any], quality: int):
    """
    Actualiza la tarjeta según SM-2.
    quality: 0..5 (5 = respuesta perfecta)
    """
    # parámetros iniciales
    ef = float(card.get("ease_factor", 2.5))
    rep = int(card.get("repetition", 0))
    interval = int(card.get("interval", 0))

    # actualizar EF
    # Formula: EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    new_ef = ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if new_ef < 1.3:
        new_ef = 1.3

    if quality < 3:
        # fallo: reiniciar repetición
        rep = 0
        interval = 1
    else:
        # correcto: incrementar repetición y calcular intervalo
        rep += 1
        if rep == 1:
            interval = 1
        elif rep == 2:
            interval = 6
        else:
            # intervalo anterior * EF (redondeado)
            interval = max(1, round(interval * new_ef))

    due_date = (today() + timedelta(days=interval)).isoformat()

    # actualizar card
    card["ease_factor"] = round(new_ef, 2)
    card["repetition"] = rep
    card["interval"] = int(interval)
    card["due"] = due_date
    card["last_review"] = datetime.now().isoformat()
    card.setdefault("history", []).append(
        {
            "date": datetime.now().isoformat(),
            "quality": quality,
            "interval": interval,
            "ease_factor": round(new_ef, 2),
        }
    )


def parse_quality_input(s: str) -> Optional[int]:
    s = s.strip()
    if not s:
        return None
    try:
        q = int(s)
        if 0 <= q <= 5:
            return q
    except ValueError:
        pass
    return None


def review*

