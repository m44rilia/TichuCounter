import json
import os
from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.graphics import Color, RoundedRectangle
import webbrowser

# --- Εδώ κάνουμε import όλα τα modules που θα χρειαστούμε:
# json, os → για αποθήκευση/φόρτωση δεδομένων
# kivy.* → όλα τα βασικά widgets του Kivy
# webbrowser → για να ανοίγουμε links (π.χ. κανόνες του παιχνιδιού σε browser)

# --- Custom font ---
LabelBase.register(name='Aptos', fn_regular='Aptos.ttf')
# Δηλώνουμε στο Kivy ότι θα χρησιμοποιήσουμε τη γραμματοσειρά Aptos.ttf
# Τώρα, κάθε Label/TextInput/Button που βάζουμε font_name='Aptos'
# θα εμφανίζει αυτό το font.

Window.clearcolor = (0.05, 0.05, 0.05, 1)
# Αλλάζουμε το default χρώμα φόντου του παραθύρου (RGBA)
# 0.05 → πολύ σκούρο γκρι (σχεδόν μαύρο)

SAVE_FILE = "saved_game.json"
# Ορισμός του ονόματος αρχείου όπου θα αποθηκεύουμε το παιχνίδι (π.χ. σκορ/ομάδες).

# --- RedButton ---
class RedButton(Button):
    # Δημιουργούμε μια custom κλάση Button που θα έχει κόκκινο background
    # και στρογγυλεμένες γωνίες (αντί για το default button του Kivy).
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)  
        # Καλεί τον constructor της Button ώστε να κρατήσουμε όλη τη βασική λειτουργικότητα

        self.font_size = 24   # Μέγεθος γραμματοσειράς του κειμένου
        self.size_hint_y = None  # Το ύψος θα είναι σταθερό, όχι αναλογικό
        self.height = 60         # Σταθερό ύψος κουμπιού
        self.color = (1,1,1,1)   # Το χρώμα του κειμένου (λευκό)
        self.background_color = (0,0,0,0)  
        # Κάνουμε το default background διάφανο (για να μη φαίνεται το κλασικό γκρι button)

        # --- Custom background ---
        with self.canvas.before:
            Color(0.8,0,0,1)  # RGB = κόκκινο (0.8, 0, 0), Alpha = 1 (αδιαφανές)
            # Σχεδιάζουμε στρογγυλεμένο ορθογώνιο σαν background του κουμπιού
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])

        # Αν αλλάξει θέση/μέγεθος το κουμπί → ενημερώνουμε και το background
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        # Ανανεώνει το background ώστε να "κολλάει" στη θέση/μέγεθος του κουμπιού
        self.rect.pos = self.pos
        self.rect.size = self.size

# --- SettingsPopup ---
class SettingsPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "Ρυθμίσεις"          # Τίτλος του popup παραθύρου
        self.size_hint = (0.8, 0.8)       # Μέγεθος παραθύρου (80% πλάτος & ύψος)
        
        # Κεντρικό layout (κάθετο) με αποστάσεις και padding
        layout = BoxLayout(orientation='vertical', spacing=15, padding=20)

        # --- Ρύθμιση έντασης ήχου ---
        layout.add_widget(Label(text="Ένταση Ήχου", font_name="Aptos", color=(1,0,0,1)))
        self.volume_slider = Slider(min=0, max=100, value=50)  # Slider με εύρος 0-100
        layout.add_widget(self.volume_slider)

        # --- Ρύθμιση μεγέθους γραμματοσειράς ---
        layout.add_widget(Label(text="Μέγεθος Γραμματοσειράς", font_name="Aptos", color=(1,0,0,1)))
        self.font_spinner = Spinner(
            text="Μεσαίο",                      # Προεπιλεγμένη επιλογή
            values=("Μικρό","Μεσαίο","Μεγάλο"), # Διαθέσιμες επιλογές
            size_hint=(None,None), size=(200,44) # Σταθερό μέγεθος
        )
        layout.add_widget(self.font_spinner)

        # --- Checkbox για Εφέ Ήχου ---
        effects_box = BoxLayout(orientation="horizontal")
        self.effects_cb = CheckBox(active=True)  # Ενεργοποιημένο εξ αρχής
        effects_box.add_widget(self.effects_cb)
        effects_box.add_widget(Label(text="Εφέ Ήχου", font_name="Aptos", color=(1,0,0,1)))
        layout.add_widget(effects_box)

        # --- Checkbox για Ειδοποιήσεις ---
        notif_box = BoxLayout(orientation="horizontal")
        self.notif_cb = CheckBox(active=True)  # Ενεργοποιημένο εξ αρχής
        notif_box.add_widget(self.notif_cb)
        notif_box.add_widget(Label(text="Ειδοποιήσεις", font_name="Aptos", color=(1,0,0,1)))
        layout.add_widget(notif_box)

        # --- Κουμπί Επαναφοράς Προεπιλογών ---
        reset_btn = Button(text="Επαναφορά Προεπιλογών", size_hint=(1,None), height=50)
        reset_btn.bind(on_press=self.reset_settings)  # Καλεί τη μέθοδο reset_settings
        layout.add_widget(reset_btn)

        # --- Κουμπί Πληροφοριών (About) ---
        about_btn = Button(text="Πληροφορίες (About)", size_hint=(1,None), height=50)
        about_btn.bind(on_press=self.show_about)  # Καλεί τη μέθοδο show_about
        layout.add_widget(about_btn)

        # --- Κουμπί Feedback / Βαθμολογία ---
        feedback_btn = Button(text="Feedback / Βαθμολογία", size_hint=(1,None), height=50)
        feedback_btn.bind(on_press=lambda x: webbrowser.open("https://example.com"))  
        # Ανοίγει σύνδεσμο στο browser
        layout.add_widget(feedback_btn)

        # --- Κουμπί Κλεισίματος Popup ---
        close_btn = Button(text="Κλείσιμο", size_hint=(1,None), height=50)
        close_btn.bind(on_press=self.dismiss)  # Κλείνει το popup
        layout.add_widget(close_btn)

        # Ορίζουμε το περιεχόμενο του popup να είναι το layout που φτιάξαμε
        self.content = layout

    def reset_settings(self, instance):
        # Επαναφέρει όλες τις ρυθμίσεις στις προεπιλεγμένες τιμές
        self.volume_slider.value = 50      # Ένταση στο 50
        self.font_spinner.text = "Μεσαίο"  # Γραμματοσειρά σε "Μεσαίο"
        self.effects_cb.active = True      # Εφέ Ήχου ενεργά
        self.notif_cb.active = True        # Ειδοποιήσεις ενεργές

    def show_about(self, instance):
        # Δημιουργεί και εμφανίζει ένα μικρό popup με πληροφορίες για την εφαρμογή
        popup = Popup(
            title="Πληροφορίες",  # Τίτλος παραθύρου
            content=Label(
                text="Tichu Counter v1.0\nΦτιαγμένο από ομάδα του Ιονίου Πανεπιστημίου", 
                color=(1,0,0,1)   # Κόκκινο χρώμα στο κείμενο
            ),
            size_hint=(0.6,0.4)   # Το μέγεθος του popup (60% πλάτος, 40% ύψος)
        )
        popup.open()  # Εμφανίζει το popup

# --- NewGameWidget ---
class NewGameWidget(FloatLayout):
    def __init__(self, root_widget, load_data=None, **kwargs):
        super().__init__(**kwargs)
        self.root_widget = root_widget  # Αναφορά στο κεντρικό widget (ώστε να μπορούμε να επιστρέψουμε στο μενού)
        self.team_a_total = 0            # Σύνολο πόντων για την Ομάδα Α
        self.team_b_total = 0            # Σύνολο πόντων για την Ομάδα Β
        self.rounds = []                 # Λίστα για να κρατάμε τα αποτελέσματα γύρων

        # --- Τίτλος ---
        self.title = Label(
            text="Νέο Παιχνίδι",          # Κείμενο του τίτλου
            font_name="Aptos",            # Γραμματοσειρά
            font_size=60,                 # Μέγεθος γραμματοσειράς
            color=(1,0,0,1),              # Κόκκινο χρώμα
            size_hint=(1,None), height=80, # Ύψος σταθερό, πλάτος όλο
            pos_hint={"center_x":0.5,"top":0.95}, # Στη μέση, κοντά στην κορυφή
            halign="center", valign="middle"      # Κείμενο κεντραρισμένο
        )
        # Κάνει το κείμενο να προσαρμόζεται στο μέγεθος του Label
        self.title.bind(size=self.title.setter("text_size"))
        # Προσθέτει τον τίτλο στο layout
        self.add_widget(self.title)

        # --- Κουμπί Επιστροφής ---
        back_btn = RedButton(
            text="Επιστροφή στο Μενού",
            size_hint=(0.2,None), height=50,
            pos_hint={"x":0.05,"y":0.85}   # Τοποθεσία κουμπιού
        )
        back_btn.font_size = 20
        back_btn.bind(on_press=self.go_back)  # Όταν πατηθεί -> εκτέλεση go_back()
        self.add_widget(back_btn)

        # --- Κουμπί Αποθήκευσης ---
        save_btn = RedButton(
            text="Αποθήκευση",
            size_hint=(0.2,None), height=50,
            pos_hint={"right":0.95,"y":0.85}  # Τοποθεσία κουμπιού
        )
        save_btn.font_size = 20
        save_btn.bind(on_press=self.save_game)  # Όταν πατηθεί -> εκτέλεση save_game()
        self.add_widget(save_btn)
        # --- Inputs για σκορ ---
        self.input_a = TextInput(
            hint_text="Σκορ Ομάδας A",  # Υπόδειξη όταν είναι άδειο
            multiline=False,            # Επιτρέπει μόνο μονή γραμμή
            font_size=28,               # Μέγεθος γραμματοσειράς
            size_hint=(0.25,None), height=90,  # Πλάτος = 25% της οθόνης, ύψος σταθερό
            pos_hint={"x":0.05,"y":0.65},      # Θέση στην οθόνη (αριστερά, σχετικά ψηλά)
            background_color=(0.2,0.2,0.2,1),  # Σκούρο γκρι background
            foreground_color=(1,1,1,1)         # Λευκό χρώμα κειμένου
        )

        self.input_b = TextInput(
            hint_text="Σκορ Ομάδας B",
            multiline=False,
            font_size=28,
            size_hint=(0.25,None), height=90,
            pos_hint={"x":0.7,"y":0.65},       # Θέση δεξιά
            background_color=(0.2,0.2,0.2,1),
            foreground_color=(1,1,1,1)
        )

        # Όταν πατάει Enter ο χρήστης, καλείται η μέθοδος add_round()
        self.input_a.bind(on_text_validate=self.add_round)
        self.input_b.bind(on_text_validate=self.add_round)

        # Προσθήκη των input fields στο layout
        self.add_widget(self.input_a)
        self.add_widget(self.input_b)

        # --- CheckBoxes για Tichu και Grand Tichu ---
        # Ομάδα A
        self.tichu_a_cb = CheckBox(pos_hint={"x":0.05,"y":0.6}, size_hint=(0.05,None))
        self.grand_tichu_a_cb = CheckBox(pos_hint={"x":0.15,"y":0.6}, size_hint=(0.05,None))

        # Ομάδα B
        self.tichu_b_cb = CheckBox(pos_hint={"x":0.7,"y":0.6}, size_hint=(0.05,None))
        self.grand_tichu_b_cb = CheckBox(pos_hint={"x":0.8,"y":0.6}, size_hint=(0.05,None))

        # Προσθήκη των κουμπιών επιλογής στο layout
        self.add_widget(self.tichu_a_cb)
        self.add_widget(self.grand_tichu_a_cb)
        self.add_widget(self.tichu_b_cb)
        self.add_widget(self.grand_tichu_b_cb)

        # --- Labels που εξηγούν τα CheckBoxes ---
        self.add_widget(Label(text="Tichu", pos_hint={"x":0.05,"y":0.625}, size_hint=(0.1,None)))
        self.add_widget(Label(text="Grand Tichu", pos_hint={"x":0.15,"y":0.625}, size_hint=(0.1,None)))
        self.add_widget(Label(text="Tichu", pos_hint={"x":0.7,"y":0.625}, size_hint=(0.1,None)))
        self.add_widget(Label(text="Grand Tichu", pos_hint={"x":0.8,"y":0.625}, size_hint=(0.1,None)))
        # --- ScrollView για το ιστορικό γύρων ---
        self.scrollview = ScrollView(
            size_hint=(0.9,0.4),            # Πιάνει το 90% του πλάτους και 40% του ύψους
            pos_hint={"center_x":0.5,"y":0.15}  # Τοποθετείται κεντρικά χαμηλά
        )
        # GridLayout που θα γεμίζει με labels για κάθε γύρο
        self.grid = GridLayout(
            cols=1,              # Μία στήλη (κάθε γύρος σε νέα γραμμή)
            spacing=10,          # Απόσταση μεταξύ των στοιχείων
            size_hint_y=None     # Το ύψος θα ορίζεται δυναμικά
        )
        # Προσαρμόζει το ύψος του grid ώστε να χωράει όλα τα στοιχεία
        self.grid.bind(minimum_height=self.grid.setter('height'))

        # Το GridLayout μπαίνει μέσα στο ScrollView
        self.scrollview.add_widget(self.grid)
        # Και το ScrollView μπαίνει στο κύριο layout
        self.add_widget(self.scrollview)

        # --- Ετικέτα για συνολικό σκορ ---
        self.total_label = Label(
            text="Συνολικό Σκορ:\nΟμάδα A: 0  |  Ομάδα B: 0",  # Αρχικό σκορ 0-0
            font_name="Aptos",
            font_size=28,
            color=(1,1,1,1),               # Λευκό κείμενο
            size_hint=(1,None), height=60,
            pos_hint={"center_x":0.5,"y":0.05}  # Κάτω κεντρικά
        )
        self.add_widget(self.total_label)

        # --- Αν υπάρχει αποθηκευμένο παιχνίδι το φορτώνει ---
        if load_data:
            self.load_saved_game(load_data)

    # --- Συνάρτηση προσθήκης νέου γύρου ---
    def add_round(self, instance=None):
        try:
            # Παίρνει το σκορ από τα input, αν είναι άδειο βάζει None
            a_score = int(self.input_a.text) if self.input_a.text.strip() != "" else None
            b_score = int(self.input_b.text) if self.input_b.text.strip() != "" else None
        except ValueError:
            # Αν ο χρήστης γράψει κάτι που δεν είναι αριθμός εμφανίζεται μήνυμα σφάλματος
            Popup(
                title="Σφάλμα",
                content=Label(text="Πρέπει να εισάγετε αριθμούς!"),
                size_hint=(0.5,0.3)
            ).open()
            return
        # --- Πόντοι για Tichu / Grand Tichu ---
        a_round = 100  # default γύρος για την ομάδα Α
        b_round = 100  # default γύρος για την ομάδα Β

        # Αν η ομάδα Α κερδίσει Tichu ή Grand Tichu παίρνει παραπάνω πόντους
        if self.tichu_a_cb.active: 
            a_round = 200
        if self.grand_tichu_a_cb.active: 
            a_round = 300

        # Αντίστοιχα για την ομάδα Β
        if self.tichu_b_cb.active: 
            b_round = 200
        if self.grand_tichu_b_cb.active: 
            b_round = 300

        # --- Ανάθεση σκορ ανάλογα με τις επιλογές ---
        if self.tichu_a_cb.active or self.grand_tichu_a_cb.active:
            # Αν η ομάδα Α έκανε Tichu/Grand Tichu → Παίρνει το δικό της σκορ, η Β μηδενίζεται
            a_score = a_round
            b_score = 0
        elif self.tichu_b_cb.active or self.grand_tichu_b_cb.active:
            # Αν η ομάδα Β έκανε Tichu/Grand Tichu → Παίρνει το δικό της σκορ, η Α μηδενίζεται
            b_score = b_round
            a_score = 0
        else:
            # Καμία επιλογή Tichu/Grand Tichu → πρέπει να έχει μπει σκορ στα πεδία
            if a_score is None and b_score is None:
                # Ο χρήστης δεν έβαλε τίποτα
                Popup(
                    title="Σφάλμα", 
                    content=Label(text="Βάλε σκορ σε ένα πεδίο!"), 
                    size_hint=(0.5,0.3)
                ).open()
                return
            if a_score is not None and b_score is not None:
                # Ο χρήστης γέμισε ΚΑΙ τα δύο πεδία → δεν επιτρέπεται
                Popup(
                    title="Σφάλμα", 
                    content=Label(text="Γέμισε μόνο ένα πεδίο, όχι και τα δύο!"), 
                    size_hint=(0.5,0.3)
                ).open()
                return
            if a_score is not None:
                # Αν δόθηκε σκορ μόνο στην ομάδα Α → συμπληρώνεται το υπόλοιπο για την Β
                b_score = 100 - a_score
            else:
                # Αν δόθηκε σκορ μόνο στην ομάδα Β → συμπληρώνεται το υπόλοιπο για την Α
                a_score = 100 - b_score
        # --- Αποθήκευση γύρου ---
        # Προσθέτει τα σκορ του γύρου στη λίστα με τους γύρους (π.χ. [(80,20), (50,50), ...])
        self.rounds.append((a_score, b_score))

        # Προσθέτει τους πόντους στον συνολικό μετρητή της κάθε ομάδας
        self.team_a_total += a_score
        self.team_b_total += b_score

        # --- Εμφάνιση γύρου στο ιστορικό ---
        # Δημιουργεί μία ετικέτα με το σκορ του γύρου (π.χ. "Γύρος 3: Ομάδα A 70 | Ομάδα B 30")
        round_label = Label(
            text=f"Γύρος {len(self.rounds)}: Ομάδα A {a_score} | Ομάδα B {b_score}",
            font_size=24, size_hint_y=None, height=40
        )
        # Προσθέτει την ετικέτα στο GridLayout μέσα στο ScrollView (δηλαδή στο ιστορικό γύρων)
        self.grid.add_widget(round_label)

        # --- Ενημέρωση συνολικού σκορ ---
        self.total_label.text = (
            f"Συνολικό Σκορ:\nΟμάδα A: {self.team_a_total}  |  Ομάδα B: {self.team_b_total}"
        )

        # --- Reset εισαγωγών ---
        # Καθαρίζει τα πεδία κειμένου και τα checkbox για τον επόμενο γύρο
        self.input_a.text = ""
        self.input_b.text = ""
        self.tichu_a_cb.active = False
        self.tichu_b_cb.active = False
        self.grand_tichu_a_cb.active = False
        self.grand_tichu_b_cb.active = False

        # --- Έλεγχος για νικητή ---
        # Αν κάποια ομάδα φτάσει τους 1000 πόντους → τελειώνει το παιχνίδι
        if self.team_a_total >= 1000 or self.team_b_total >= 1000:
            winner = "Ομάδα A" if self.team_a_total >= 1000 else "Ομάδα B"

            # Popup για το τέλος του παιχνιδιού και εμφάνιση νικητή
            Popup(
                title="Τέλος Παιχνιδιού", 
                content=Label(text=f"Νικήτρια: {winner}!"), 
                size_hint=(0.6,0.4)
            ).open()

            # Παίζει ήχο νίκης (αν υπάρχει το αρχείο win_sound.wav)
            sound = SoundLoader.load("win_sound.wav")
            if sound:
                sound.play()

    # --- Αποθήκευση παιχνιδιού ---
    def save_game(self, instance):
        # Φτιάχνει ένα dictionary με όλους τους γύρους και τα συνολικά σκορ
        data = {
            "rounds": self.rounds,
            "team_a_total": self.team_a_total,
            "team_b_total": self.team_b_total
        }

        # Γράφει το dictionary σε JSON αρχείο (SAVE_FILE), με UTF-8 για ελληνικά
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        # Εμφανίζει Popup ότι η αποθήκευση ολοκληρώθηκε
        Popup(
            title="Αποθήκευση",
            content=Label(text="Το παιχνίδι αποθηκεύτηκε!"),
            size_hint=(0.5,0.3)
        ).open()


    # --- Φόρτωση αποθηκευμένου παιχνιδιού ---
    def load_saved_game(self, data):
        # Παίρνει δεδομένα (γύρους + σκορ) από το JSON και τα φορτώνει στη μνήμη
        self.rounds = data["rounds"]
        self.team_a_total = data["team_a_total"]
        self.team_b_total = data["team_b_total"]

        # Προσθέτει ξανά κάθε γύρο στο GridLayout (ιστορικό)
        for i, (a, b) in enumerate(self.rounds, 1):
            round_label = Label(
                text=f"Γύρος {i}: Ομάδα A {a} | Ομάδα B {b}",
                font_size=24, size_hint_y=None, height=40
            )
            self.grid.add_widget(round_label)

        # Ενημερώνει την ετικέτα με τα συνολικά σκορ
        self.total_label.text = (
            f"Συνολικό Σκορ:\nΟμάδα A: {self.team_a_total}  |  Ομάδα B: {self.team_b_total}"
        )


    # --- Επιστροφή στο κυρίως μενού ---
    def go_back(self, instance):
        # Επιστρέφει στην αρχική οθόνη (main menu) καλώντας τη μέθοδο του root_widget
        self.root_widget.show_main_menu()
# --- MainMenu --- 
class MainMenu(FloatLayout):
    def __init__(self, root_widget, **kwargs):
        super().__init__(**kwargs)
        self.root_widget = root_widget

        # --- Φόντο ---
        self.bg_image = Image(
            source='dragon_sketch.png', 
            size_hint=(1,1), 
            allow_stretch=True, 
            keep_ratio=True, 
            opacity=0.08
        )
        self.add_widget(self.bg_image)

        # --- Κουμπί Ρυθμίσεων (Settings) ---
        self.settings_btn = Button(
            size_hint=(None,None), size=(50,50), 
            pos_hint={'right':0.98,'top':0.95},
            background_normal='gear_icon.png', border=(0,0,0,0)
        )
        self.settings_btn.bind(on_press=self.open_settings)  # ανοίγει το popup ρυθμίσεων
        self.add_widget(self.settings_btn)

        # --- Τίτλος --- 
        self.title = Label(
            text='Tichu Counter', font_name='Aptos', font_size=52, bold=True,
            color=(1,0,0,1), size_hint=(1,None), height=100, 
            pos_hint={'center_x':0.5,'top':0.95},
            halign='center', valign='middle'
        )
        self.title.bind(size=self.title.setter('text_size'))  # για σωστό wrap του κειμένου
        self.add_widget(self.title)

        # --- Κουμπιά Μενού (Νέο παιχνίδι, Φόρτωση, Leaderboard) ---
        buttons_box = BoxLayout(
            orientation='vertical', spacing=20, size_hint=(0.5,None), height=300,
            pos_hint={'center_x':0.5,'center_y':0.4}
        )
        
        # Νέο παιχνίδι
        new_game_btn = RedButton(text='Νέο Παιχνίδι')
        new_game_btn.bind(on_press=self.new_game)

        # Φόρτωση αποθηκευμένου παιχνιδιού
        load_game_btn = RedButton(text='Αποθηκευμένο Παιχνίδι')
        load_game_btn.bind(on_press=self.load_game)

        # Leaderboard
        leaderboard_btn = RedButton(text='Leaderboard')
        leaderboard_btn.bind(on_press=self.leaderboard)

        # Προσθήκη κουμπιών στο BoxLayout
        buttons_box.add_widget(new_game_btn)
        buttons_box.add_widget(load_game_btn)
        buttons_box.add_widget(leaderboard_btn)
        self.add_widget(buttons_box)
        
    # Άνοιγμα popup ρυθμίσεων
    def open_settings(self, instance):
     SettingsPopup().open()  # Δημιουργεί και ανοίγει το παράθυρο SettingsPopup

    # Ξεκινά νέο παιχνίδι
    def new_game(self, instance):
     self.root_widget.show_new_game()  # Καλεί τη μέθοδο του root widget για να εμφανίσει την οθόνη νέου παιχνιδιού

    # Φόρτωση αποθηκευμένου παιχνιδιού
    def load_game(self, instance):
     if os.path.exists(SAVE_FILE):  # Ελέγχει αν υπάρχει αποθηκευμένο αρχείο
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)  # Διαβάζει τα δεδομένα
        self.root_widget.show_new_game(load_data=data)  # Εμφανίζει το νέο παιχνίδι με τα δεδομένα
     else:
        # Αν δεν υπάρχει αποθηκευμένο αρχείο, εμφανίζει popup σφάλματος
        Popup(
            title="Σφάλμα", 
            content=Label(text="Δεν υπάρχει αποθηκευμένο παιχνίδι!"), 
            size_hint=(0.5,0.3)
        ).open()

    # Εμφάνιση Leaderboard
    def leaderboard(self, instance):
        self.root_widget.clear_widgets()  # Καθαρίζει όλα τα widgets από το root
        self.root_widget.add_widget(
           LeaderboardWidget(root_widget=self.root_widget)  # Προσθέτει το widget του leaderboard
    )
# --- RootWidget ---
class RootWidget(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Δημιουργεί και προσθέτει την κύρια οθόνη μενού στην εφαρμογή
        self.main_menu = MainMenu(root_widget=self)
        self.add_widget(self.main_menu)

    # Εμφανίζει την κύρια οθόνη μενού
    def show_main_menu(self):
        self.clear_widgets()  # Καθαρίζει όλα τα widgets
        self.add_widget(self.main_menu)  # Προσθέτει ξανά το main menu

    # Εμφανίζει την οθόνη νέου παιχνιδιού
    # Αν δώσουμε load_data, φορτώνει αποθηκευμένο παιχνίδι
    def show_new_game(self, load_data=None):
        self.clear_widgets()  # Καθαρίζει όλα τα widgets
        self.add_widget(NewGameWidget(root_widget=self, load_data=load_data))  # Προσθέτει νέο παιχνίδι

# --- Leaderboard ---
class LeaderboardWidget(FloatLayout):
    def __init__(self, root_widget, **kwargs):
        super().__init__(**kwargs)
        self.root_widget = root_widget
        # Προσθέτει τον τίτλο "Leaderboard"
        self.add_widget(Label(text="Leaderboard", font_size=48, pos_hint={"center_x":0.5,"top":0.9}))
        # Προσθέτει κουμπί επιστροφής
        back_btn = RedButton(text="Επιστροφή", size_hint=(0.2,None), height=50, pos_hint={"x":0.05,"y":0.05})
        back_btn.bind(on_press=self.go_back)  # Συνδέει την ενέργεια με τη μέθοδο go_back
        self.add_widget(back_btn)

    # Επιστρέφει στην κύρια οθόνη μενού
    def go_back(self, instance):
        self.root_widget.show_main_menu()

# --- App ---
class TichuCounterApp(App):
    # Δημιουργεί το root widget της εφαρμογής
    def build(self):
        return RootWidget()  # Επιστρέφει το RootWidget για το App

# Εκκίνηση εφαρμογής
if __name__ == '__main__':
    TichuCounterApp().run()

