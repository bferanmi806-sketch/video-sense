"""Model answers split into clean fields, with or without markdown bold."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import strom  # noqa: E402

GANZES = ["BOGEN", "WENDEPUNKTE", "STIMMUNG", "HANDSCHRIFT", "ANTWORT"]


class ZerlegeTest(unittest.TestCase):
    def test_plain_field_names(self):
        aus = strom.zerlege(
            "PASSIERT: A ball rolls.\nBEWEGUNG: To the right.\nGEFUEHL: Calm.")
        self.assertEqual(aus["passiert"], "A ball rolls.")
        self.assertEqual(aus["bewegung"], "To the right.")
        self.assertEqual(aus["gefuehl"], "Calm.")
        self.assertEqual(aus["erinnert"], "")
        self.assertEqual(aus["idee"], "")

    def test_bold_with_colon_inside(self):
        aus = strom.zerlege(
            "**PASSIERT:** A ball rolls.\n**BEWEGUNG:** To the right.\n**GEFUEHL:** Calm.")
        self.assertEqual(aus["passiert"], "A ball rolls.")
        self.assertEqual(aus["bewegung"], "To the right.")
        self.assertEqual(aus["gefuehl"], "Calm.")

    def test_bold_with_colon_outside(self):
        aus = strom.zerlege(
            "**PASSIERT**: A ball rolls.\n**BEWEGUNG**: To the right.")
        self.assertEqual(aus["passiert"], "A ball rolls.")
        self.assertEqual(aus["bewegung"], "To the right.")

    def test_no_fields_keeps_whole_answer(self):
        aus = strom.zerlege("Just a sentence without fields.")
        self.assertEqual(aus["passiert"], "Just a sentence without fields.")


class ZerlegeGanzesTest(unittest.TestCase):
    def test_plain_field_names(self):
        aus = strom.zerlege_felder(
            "BOGEN: It builds up.\nSTIMMUNG: Quiet.\nANTWORT: Yes.", GANZES)
        self.assertEqual(aus["bogen"], "It builds up.")
        self.assertEqual(aus["stimmung"], "Quiet.")
        self.assertEqual(aus["antwort"], "Yes.")
        self.assertEqual(aus["wendepunkte"], "")

    def test_bold_with_colon_inside(self):
        aus = strom.zerlege_felder(
            "**BOGEN:** It builds up.\n**STIMMUNG:** Quiet.", GANZES)
        self.assertEqual(aus["bogen"], "It builds up.")
        self.assertEqual(aus["stimmung"], "Quiet.")

    def test_bold_with_colon_outside(self):
        aus = strom.zerlege_felder(
            "**BOGEN**: It builds up.\n**STIMMUNG**: Quiet.", GANZES)
        self.assertEqual(aus["bogen"], "It builds up.")
        self.assertEqual(aus["stimmung"], "Quiet.")


class WiderspruecheSchnittTest(unittest.TestCase):
    NO_CUT_SENTENCES = [
        "Kein Schnitt.",
        "Kein harter Schnitt, die Kamera ruht.",
        "Ohne harten Schnitt.",
        "Ohne einen Schnitt laeuft es weiter.",
    ]

    def test_no_cut_phrases_without_measured_cut(self):
        for text in self.NO_CUT_SENTENCES:
            with self.subTest(text=text):
                self.assertEqual(
                    strom.widersprueche({"passiert": text, "bewegung": ""}, {}),
                    [],
                )

    def test_no_cut_phrases_with_measured_cut(self):
        for text in self.NO_CUT_SENTENCES:
            with self.subTest(text=text):
                self.assertEqual(
                    strom.widersprueche(
                        {"passiert": text, "bewegung": ""},
                        {"schnitte": [1.0]},
                    ),
                    ["Modell sagt 'kein Schnitt', gemessen sind 1."],
                )

    def test_hard_cut_without_measured_cut_still_warns(self):
        self.assertEqual(
            strom.widersprueche(
                {"passiert": "Ein harter Schnitt auf das Gesicht.", "bewegung": ""},
                {},
            ),
            ["Modell nennt einen Schnitt, gemessen ist keiner in diesem Clip."],
        )


if __name__ == "__main__":
    unittest.main()
