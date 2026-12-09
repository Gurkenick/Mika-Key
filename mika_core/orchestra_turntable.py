import hashlib
import time

class SheetMusic:
    def __init__(self, title: str, initial_question: str, start_urgency: int):
        self.title = title
        self.initial_question = initial_question
        self.urgency = start_urgency
        self.sheet_id = hashlib.sha256(f"{title}|{initial_question}".encode()).hexdigest()[:6]

class MusicianDialogueNode:
    def __init__(self, name: str, group: str, personality: str):
        self.name = name
        self.group = group
        self.personality = personality

    def listen_and_respond(self, round_num: int, dialogue_history: list) -> dict:
        last_msg = dialogue_history[-1]["text"] if dialogue_history else ""

        # Runde 1: Blaeser werfen eine mutige Idee / Frage in den Raum (CALL)
        if self.group == "Blaeser" and round_num == 1:
            return {
                "spoke": True,
                "urgency_delta": +2,
                "text": "CALL: Ich schlage vor, die Leistung radikal zu drosseln, um maximal Energie zu sparen!"
            }

        # Runde 2: Streicher hoeren zu, widersprechen aus Erfahrung (COUNTER-RESPONSE)
        if self.group == "Streicher" and "radikal zu drosseln" in last_msg:
            return {
                "spoke": True,
                "urgency_delta": +2,
                "text": "VETO-ANTWORT: Stopp! Meine Erinnerung zeigt: Radikale Drosselung fuehrt bei Lastspitzen zum Kollaps!"
            }

        # Runde 3: Klavier vermittelt zwischen beiden Stimmen (SYNTHESIS)
        if self.group == "Klavier" and "VETO-ANTWORT" in last_msg:
            return {
                "spoke": True,
                "urgency_delta": -3,
                "text": "SYNTHESE: Ich verbinde eure Ideen -> Wir nutzen die Tangente (105W). Sparsam, aber sturmfest!"
            }

        # Runde 4: Trommeln pruefen den Konsens und beruhigen den Takt (CONFIRMATION)
        if self.group == "Trommeln" and "SYNTHESE" in last_msg:
            return {
                "spoke": True,
                "urgency_delta": -3,
                "text": "TAKT-FREIGABE: Konsens von allen gehoert & DNA-geprueft. Ich fahre den Plattenspieler wieder runter."
            }

        return {"spoke": False, "urgency_delta": 0, "text": ""}

class ConversationalTurntable:
    def __init__(self):
        self.rpm = 33.3
        self.musicians = [
            MusicianDialogueNode("Ideen_Trompete", "Blaeser", "Impulsiv & kreativ"),
            MusicianDialogueNode("Kontext_Cello", "Streicher", "Vorsichtig & erfahrungsbasiert"),
            MusicianDialogueNode("Synthese_Piano", "Klavier", "Ausgleichend & loesungsorientiert"),
            MusicianDialogueNode("Perkussion_Guard", "Trommeln", "Unbestechlicher Taktgeber")
        ]

    def update_rpm(self, urgency: int) -> str:
        urgency = max(1, min(10, urgency))
        if urgency >= 7:
            self.rpm = 45.0
            return f"45.0 RPM (HITZIGE DISKUSSION | Dringlichkeit {urgency}/10)"
        elif urgency <= 3:
            self.rpm = 16.6
            return f"16.6 RPM (ENTSCHLEUNIGT / KONSENS | Dringlichkeit {urgency}/10)"
        else:
            self.rpm = 33.3
            return f"33.3 RPM (AKTIVER DIALOG | Dringlichkeit {urgency}/10)"

    def jam_session(self, sheet: SheetMusic):
        urgency = sheet.urgency
        dialogue_history = [{"speaker": "NOTENBLATT", "text": sheet.initial_question}]

        print(f"\n=================================================================")
        print(f"   JAM-SESSION [{sheet.sheet_id}]: '{sheet.title}'")
        print(f"   Impuls: {sheet.initial_question}")
        print(f"   Start-Tempo: {self.update_rpm(urgency)}")
        print("=================================================================")

        for round_num in range(1, 5):
            print(f"\n  --- Takt-Runde {round_num} ---")
            for m in self.musicians:
                reply = m.listen_and_respond(round_num, dialogue_history)
                if reply["spoke"]:
                    urgency = max(1, min(10, urgency + reply["urgency_delta"]))
                    speed_info = self.update_rpm(urgency)
                    dialogue_history.append({"speaker": m.name, "text": reply["text"]})
                    print(f"    [{m.group:<9} | {m.name}] -> {reply['text']}")
                    print(f"       [PLATTENSPIELER] {speed_info}")
                    time.sleep(0.4)

if __name__ == "__main__":
    turntable = ConversationalTurntable()
    impuls = SheetMusic(
        title="Energie- vs. Stabilitaets-Dilemma",
        initial_question="Wie sparen wir maximal Strom, ohne dass das System bei Lastspitzen ruckelt?",
        start_urgency=5
    )
    turntable.jam_session(impuls)
