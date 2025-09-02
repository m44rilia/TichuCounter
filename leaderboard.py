from kivy.app import App
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import Color, RoundedRectangle

# φέρνεις την λογική του τουρνουά
from tichu_tournament import Tournament  

# ρυθμίσεις παραθύρου
Window.size = (480, 800)
Window.clearcolor = (0, 0, 0, 1)
LabelBase.register(name='Aptos', fn_regular='Aptos.ttf')

# popup για error/info
def show_popup(title, message):
    layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
    lbl = Label(text=message, font_name='Aptos', font_size=20,
                halign='center', valign='middle')
    lbl.bind(size=lbl.setter('text_size'))
    layout.add_widget(lbl)

    btn = Button(text='OK', size_hint_y=None, height=50,
                 background_color=(0.5, 0.1, 0.1, 1),
                 font_size=20, font_name='Aptos')
    popup = Popup(title=title, content=layout, size_hint=(None, None),
                  size=(320, 220), auto_dismiss=False)
    btn.bind(on_press=popup.dismiss)
    layout.add_widget(btn)
    popup.open()

# custom κουμπί με περίγραμμα
class BorderedButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(1, 0, 0, 0.4)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# στυλ για inputs και buttons
btn_style = {
    'font_name': 'Aptos',
    'font_size': 24,
    'bold': True,
    'color': (1, 0, 0, 1),
    'background_color': (0, 0, 0, 0),
    'size_hint': (0.4, None),
    'height': 70,
    'pos_hint': {'center_x': 0.5}
}
input_style = {
    'font_name': 'Aptos',
    'font_size': 20,
    'background_color': (1, 1, 1, 1),
    'foreground_color': (0, 0, 0, 1),
    'halign': 'center',
    'size_hint': (0.4, None),
    'height': 70,
    'pos_hint': {'center_x': 0.5}
}

# ----------- ΟΘΟΝΗ ΕΙΣΑΓΩΓΗΣ ----------------
class InputScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bg_image = Image(source='dragon_sketch.png',
                              size_hint=(1, 1), allow_stretch=True,
                              keep_ratio=True, opacity=0.08)
        self.add_widget(self.bg_image)

        self.layout = BoxLayout(orientation='vertical', spacing=15, padding=20)

        title = Label(text="Εισαγωγή ομάδων του τουρνουά",
                      font_size=28, font_name='Aptos',
                      color=(1, 0, 0, 1),
                      halign='center', valign='middle',
                      size_hint_y=None, height=50)
        title.bind(size=title.setter('text_size'))
        self.layout.add_widget(title)

        self.count_input = TextInput(hint_text="Αριθμός ομάδων",
                                     input_filter='int',
                                     multiline=False, **input_style)

        self.create_btn = BorderedButton(text="Δημιουργία Φορμών", **btn_style)
        self.create_btn.bind(on_press=self.create_inputs)

        self.teams_container = ScrollView(size_hint=(1, None), size=(480, 300))
        self.teams_layout = GridLayout(cols=1, size_hint_y=None, spacing=8)
        self.teams_layout.bind(minimum_height=self.teams_layout.setter('height'))
        self.teams_container.add_widget(self.teams_layout)

        self.start_btn = BorderedButton(text="Έναρξη Τουρνουά", **btn_style)
        self.start_btn.bind(on_press=self.start_tournament)

        self.layout.add_widget(self.count_input)
        self.layout.add_widget(self.create_btn)
        self.layout.add_widget(self.teams_container)
        self.layout.add_widget(self.start_btn)
        self.add_widget(self.layout)

        self.team_inputs = []

    def create_inputs(self, instance):
        self.team_inputs.clear()
        self.teams_layout.clear_widgets()
        count_text = self.count_input.text.strip()

        if not count_text.isdigit():
            show_popup("Σφάλμα", "Παρακαλώ εισάγετε έγκυρο αριθμό.")
            return

        count = int(count_text)
        if count < 2:
            show_popup("Σφάλμα", "Απαιτούνται τουλάχιστον 2 ομάδες.")
            return
        if count % 2 != 0:
            show_popup("Σφάλμα", "Ο αριθμός πρέπει να είναι άρτιος.")
            return

        for i in range(count):
            ti = TextInput(hint_text=f"Ομάδα {i+1}",
                           multiline=False, **input_style)
            self.team_inputs.append(ti)
            self.teams_layout.add_widget(ti)

    def start_tournament(self, instance):
        names = [ti.text.strip() for ti in self.team_inputs if ti.text.strip()]
        if len(names) % 2 != 0:
            show_popup("Σφάλμα", "Ο αριθμός ομάδων πρέπει να είναι άρτιος.")
            return
        if len(names) < 2:
            show_popup("Σφάλμα", "Εισάγετε τουλάχιστον 2 ομάδες.")
            return
        self.manager.tournament = Tournament(names)
        self.manager.current = 'match'

# ----------- ΟΘΟΝΗ ΑΓΩΝΩΝ ----------------
class MatchEntryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bg_image = Image(source='dragon_sketch.png',
                              size_hint=(1, 1), allow_stretch=True,
                              keep_ratio=True, opacity=0.08)
        self.add_widget(self.bg_image)

        self.layout = BoxLayout(orientation='vertical', spacing=15, padding=20)

        self.match_label = Label(text="", font_size=26, font_name='Aptos',
                                 color=(1, 0, 0, 1),
                                 halign='center', valign='middle')
        self.match_label.bind(size=self.match_label.setter('text_size'))

        self.score1_input = TextInput(hint_text="Σκορ Ομάδας 1",
                                      input_filter='int', multiline=False,
                                      **input_style)
        self.score2_input = TextInput(hint_text="Σκορ Ομάδας 2",
                                      input_filter='int', multiline=False,
                                      **input_style)

        self.submit_btn = BorderedButton(text="Καταχώρηση και Επόμενο", **btn_style)
        self.submit_btn.bind(on_press=self.submit_result)

        self.layout.add_widget(self.match_label)
        self.layout.add_widget(self.score1_input)
        self.layout.add_widget(self.score2_input)
        self.layout.add_widget(self.submit_btn)
        self.add_widget(self.layout)

    def on_enter(self):
        self.load_next_match()

    def load_next_match(self):
        tour = self.manager.tournament
        if tour.has_next_match():
            match = tour.get_next_match()
            self.match_label.text = f"{match.team1.name} vs {match.team2.name}"
            self.score1_input.text = ""
            self.score2_input.text = ""
        else:
            if not tour.finished:
                tour.generate_matches()
                self.load_next_match()
            elif tour.is_finished():
                self.manager.current = 'leaderboard'

    def submit_result(self, instance):
        try:
            score1 = int(self.score1_input.text)
            score2 = int(self.score2_input.text)
        except ValueError:
            show_popup("Σφάλμα", "❗ Εισάγετε έγκυρους αριθμούς")
            return

        if score1 == score2:
            show_popup("Σφάλμα", "❗ Δεν μπορεί να υπάρχει ισοπαλία")
            return

        self.manager.tournament.submit_match_result(score1, score2)
        self.load_next_match()

# ----------- ΟΘΟΝΗ ΚΑΤΑΤΑΞΗΣ ----------------
class LeaderboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bg_image = Image(source='dragon_sketch.png',
                              size_hint=(1, 1), allow_stretch=True,
                              keep_ratio=True, opacity=0.08)
        self.add_widget(self.bg_image)

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        self.title = Label(text="Τελική Κατάταξη",
                           font_size=28, font_name='Aptos',
                           color=(1, 0, 0, 1), bold=True,
                           size_hint_y=None, height=60,
                           halign='center', valign='middle')
        self.title.bind(size=self.title.setter('text_size'))

        self.scroll = ScrollView()
        self.board = BoxLayout(orientation='vertical', size_hint_y=None, spacing=2)
        self.board.bind(minimum_height=self.board.setter('height'))
        self.scroll.add_widget(self.board)

        self.back_btn = BorderedButton(text="Νέα Εισαγωγή", **btn_style)
        self.back_btn.bind(on_press=self.reset_app)

        self.layout.add_widget(self.title)
        self.layout.add_widget(self.scroll)
        self.layout.add_widget(self.back_btn)
        self.add_widget(self.layout)

    def on_enter(self):
        self.board.clear_widgets()
        header = BoxLayout(size_hint_y=None, height=40)
        headers = ["Θέση", "Ομάδα", "Νίκες", "Ήττες", "Πόντοι"]
        for h in headers:
            lbl = Label(text=h, font_name='Aptos', font_size=20,
                        bold=True, color=(1, 0, 0, 1),
                        halign='center', valign='middle')
            lbl.bind(size=lbl.setter('text_size'))
            header.add_widget(lbl)
        self.board.add_widget(header)

        leaderboard = self.manager.tournament.get_leaderboard()
        for i, team in enumerate(leaderboard):
            row = BoxLayout(size_hint_y=None, height=40)
            with row.canvas.before:
                if i % 2 == 0:
                    Color(0.15, 0.15, 0.15, 0.3)
                else:
                    Color(0.25, 0.25, 0.25, 0.3)
                rect = RoundedRectangle(pos=row.pos, size=row.size, radius=[0])

            row.bind(pos=lambda inst, val: setattr(rect, 'pos', val),
                     size=lambda inst, val: setattr(rect, 'size', val))

            data = [str(team.rank), team.name,
                    str(team.wins), str(team.losses), str(team.total_points)]
            for d in data:
                lbl = Label(text=d, font_name='Aptos', font_size=18,
                            color=(1, 1, 1, 1),
                            halign='center', valign='middle')
                lbl.bind(size=lbl.setter('text_size'))
                row.add_widget(lbl)

            self.board.add_widget(row)

    def reset_app(self, instance):
        self.manager.current = 'input'

# ----------- APP ----------------
class TichuApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(InputScreen(name='input'))
        sm.add_widget(MatchEntryScreen(name='match'))
        sm.add_widget(LeaderboardScreen(name='leaderboard'))
        sm.tournament = None
        return sm

if __name__ == '__main__':
    TichuApp().run()
