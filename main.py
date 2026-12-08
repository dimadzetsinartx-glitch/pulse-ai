from pathlib import Path
import threading
import time

from google import genai
from google.genai import types
from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle, Triangle
from kivy.metrics import dp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.camera import Camera
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.utils import platform

BASE_DIR = Path(__file__).resolve().parent
CAPTURES_DIR = BASE_DIR / "pulse_captures"
STORE_FILE = str(BASE_DIR / "pulse_storage.json")
MODEL_NAME = "gemini-3.5-flash-lite"

FONT_CHOICES = {
    "Segoe UI": [
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/segoeuil.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Calibri": [
        Path("C:/Windows/Fonts/calibri.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Consolas": [
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("/system/fonts/DroidSansMono.ttf"),
    ],
    "Georgia": [
        Path("C:/Windows/Fonts/georgia.ttf"),
        Path("/system/fonts/NotoSerif-Regular.ttf"),
    ],
    "Arial": [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Tahoma": [
        Path("C:/Windows/Fonts/tahoma.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Trebuchet MS": [
        Path("C:/Windows/Fonts/trebuc.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Verdana": [
        Path("C:/Windows/Fonts/verdana.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
    ],
    "Impact": [
        Path("C:/Windows/Fonts/impact.ttf"),
        Path("/system/fonts/Roboto-Bold.ttf"),
    ],
    "Lucida Console": [
        Path("C:/Windows/Fonts/lucon.ttf"),
        Path("/system/fonts/DroidSansMono.ttf"),
    ],
    "Roboto": [
        Path("C:/Windows/Fonts/Roboto-Regular.ttf"),
        Path("/system/fonts/Roboto-Regular.ttf"),
        Path("C:/Windows/Fonts/segoeui.ttf"),
    ],
    "Droid Sans": [
        Path("/system/fonts/DroidSans.ttf"),
        Path("C:/Windows/Fonts/segoeui.ttf"),
    ],
}

_REGISTERED_FONTS: dict[str, str] = {}


def resolve_font_name(choice_name: str) -> str:
    if choice_name in _REGISTERED_FONTS:
        return _REGISTERED_FONTS[choice_name]

    paths = FONT_CHOICES.get(choice_name, [])
    for p in paths:
        if p.exists():
            try:
                tag = f"PulseFont_{choice_name.replace(' ', '_')}"
                LabelBase.register(name=tag, fn_regular=str(p))
                _REGISTERED_FONTS[choice_name] = tag
                return tag
            except Exception:
                pass

    _REGISTERED_FONTS[choice_name] = "Roboto"
    return "Roboto"


THEMES = {
    "Звездопад": {
        "bg": (0.045, 0.012, 0.020, 1),
        "panel": (0.11, 0.022, 0.040, 0.96),
        "border": (0.58, 0.07, 0.17, 0.90),
        "user_bg": (0.31, 0.035, 0.09, 0.96),
        "bot_bg": (0.13, 0.026, 0.050, 0.96),
        "accent": (0.82, 0.03, 0.16, 1),
        "bright": (1.0, 0.18, 0.36, 1),
        "particle": (1.0, 0.28, 0.44, 0.88),
        "effect": "starfall",
    },
    "Пульс": {
        "bg": (0.05, 0.010, 0.018, 1),
        "panel": (0.125, 0.020, 0.038, 0.96),
        "border": (0.64, 0.06, 0.16, 0.92),
        "user_bg": (0.36, 0.038, 0.095, 0.96),
        "bot_bg": (0.14, 0.024, 0.048, 0.96),
        "accent": (0.88, 0.04, 0.18, 1),
        "bright": (1.0, 0.24, 0.40, 1),
        "particle": (1.0, 0.18, 0.34, 0.95),
        "effect": "ecg_pulse",
    },
    "Кровавый бархат": {
        "bg": (0.07, 0.014, 0.024, 1),
        "panel": (0.155, 0.026, 0.046, 0.96),
        "border": (0.60, 0.09, 0.17, 0.90),
        "user_bg": (0.39, 0.05, 0.11, 0.96),
        "bot_bg": (0.18, 0.032, 0.060, 0.96),
        "accent": (0.72, 0.04, 0.14, 1),
        "bright": (1.0, 0.28, 0.42, 1),
        "particle": (1.0, 0.42, 0.52, 0.78),
        "effect": "drift_dots",
    },
    "Неоновый кармин": {
        "bg": (0.035, 0.012, 0.024, 1),
        "panel": (0.095, 0.024, 0.048, 0.96),
        "border": (0.66, 0.07, 0.25, 0.90),
        "user_bg": (0.37, 0.025, 0.12, 0.96),
        "bot_bg": (0.12, 0.024, 0.058, 0.96),
        "accent": (0.94, 0.05, 0.26, 1),
        "bright": (1.0, 0.18, 0.46, 1),
        "particle": (1.0, 0.20, 0.48, 0.85),
        "effect": "rays",
    },
    "Вулканический уголь": {
        "bg": (0.038, 0.018, 0.018, 1),
        "panel": (0.10, 0.034, 0.034, 0.96),
        "border": (0.62, 0.14, 0.10, 0.90),
        "user_bg": (0.33, 0.065, 0.055, 0.96),
        "bot_bg": (0.14, 0.042, 0.040, 0.96),
        "accent": (0.85, 0.11, 0.08, 1),
        "bright": (1.0, 0.30, 0.20, 1),
        "particle": (1.0, 0.38, 0.20, 0.88),
        "effect": "embers_up",
    },
    "Тёмная вишня": {
        "bg": (0.055, 0.010, 0.028, 1),
        "panel": (0.125, 0.022, 0.056, 0.96),
        "border": (0.54, 0.06, 0.21, 0.90),
        "user_bg": (0.31, 0.038, 0.12, 0.96),
        "bot_bg": (0.14, 0.026, 0.065, 0.96),
        "accent": (0.68, 0.03, 0.19, 1),
        "bright": (1.0, 0.24, 0.46, 1),
        "particle": (0.96, 0.32, 0.52, 0.68),
        "effect": "wave_grid",
    },
    "Багровый шторм": {
        "bg": (0.03, 0.008, 0.014, 1),
        "panel": (0.09, 0.020, 0.030, 0.96),
        "border": (0.58, 0.05, 0.12, 0.90),
        "user_bg": (0.35, 0.028, 0.065, 0.96),
        "bot_bg": (0.12, 0.020, 0.038, 0.96),
        "accent": (0.82, 0.02, 0.11, 1),
        "bright": (1.0, 0.20, 0.28, 1),
        "particle": (1.0, 0.22, 0.30, 0.82),
        "effect": "streaks",
    },
    "Полночь и рубин": {
        "bg": (0.022, 0.008, 0.014, 1),
        "panel": (0.08, 0.018, 0.030, 0.96),
        "border": (0.52, 0.05, 0.16, 0.90),
        "user_bg": (0.28, 0.028, 0.072, 0.96),
        "bot_bg": (0.11, 0.022, 0.042, 0.96),
        "accent": (0.76, 0.02, 0.16, 1),
        "bright": (1.0, 0.16, 0.36, 1),
        "particle": (1.0, 0.25, 0.42, 0.78),
        "effect": "rings",
    },
}

LANGUAGES = {
    "Русский": {
        "speech_locale": "ru-RU",
        "enter_title": "PULSE AI",
        "enter_desc": "Введи Gemini API ключ один раз — он сохранится на устройстве.",
        "key_hint": "Вставь ключ AQ...",
        "key_err": "Введи API-ключ.",
        "login": "ВОЙТИ",
        "settings_btn": "Настройки",
        "voice_err": "Голосовой ввод недоступен: установи SpeechRecognition и PyAudio.",
        "voice_unrecognized": "Речь не распознана, попробуй ещё раз.",
        "cam_title": "КАМЕРА",
        "snap_btn": "Снять",
        "close_btn": "Закрыть",
        "photo_selected": "Прикреплено: {name}",
        "photo_clear": "Убрать",
        "msg_hint": "Напиши сообщение или воспользуйся кнопками...",
        "welcome": "Pulse AI готов ({device}). Выбирай тему, язык и шрифт в настройках!",
        "dev_pc": "ПК",
        "dev_phone": "Телефон",
        "settings_title": "НАСТРОЙКИ",
        "theme_label": "Тема фона",
        "lang_label": "Язык",
        "font_label": "Шрифт",
        "fast_mode_label": "Быстрые короткие ответы",
        "large_font_label": "Крупный шрифт чата",
        "clear_chat_btn": "Очистить чат",
        "reset_key_btn": "Сменить API-ключ",
        "sys_fast": "Ты — Pulse AI. Отвечай максимально быстро, кратко и по делу на русском языке.",
        "sys_detail": "Ты — Pulse AI. Отвечай чётко, подробно и структурированно на русском языке.",
        "err_prefix": "Ошибка: {err}",
        "cam_err": "Камера недоступна на этом устройстве.",
    },
    "Українська": {
        "speech_locale": "uk-UA",
        "enter_title": "PULSE AI",
        "enter_desc": "Введи Gemini API ключ один раз — він збережеться на пристрої.",
        "key_hint": "Встав ключ AQ...",
        "key_err": "Введи API-ключ.",
        "login": "УВІЙТИ",
        "settings_btn": "Налаштування",
        "voice_err": "Голосовий ввід недоступний: встанови SpeechRecognition та PyAudio.",
        "voice_unrecognized": "Мову не розпізнано, спробуй ще раз.",
        "cam_title": "КАМЕРА",
        "snap_btn": "Зняти",
        "close_btn": "Закрити",
        "photo_selected": "Прикріплено: {name}",
        "photo_clear": "Прибрати",
        "msg_hint": "Напиши запит або скористайся кнопками...",
        "welcome": "Pulse AI готовий ({device}). Обирай тему, мову та шрифт у налаштуваннях!",
        "dev_pc": "ПК",
        "dev_phone": "Телефон",
        "settings_title": "НАЛАШТУВАННЯ",
        "theme_label": "Тема фону",
        "lang_label": "Мова",
        "font_label": "Шрифт",
        "fast_mode_label": "Швидкі короткі відповіді",
        "large_font_label": "Великий шрифт чату",
        "clear_chat_btn": "Очистити чат",
        "reset_key_btn": "Змінити API-ключ",
        "sys_fast": "Ти — Pulse AI. Відповідай максимально швидко, коротко і по суті українською мовою.",
        "sys_detail": "Ти — Pulse AI. Відповідай чітко, детально і структуровано українською мовою.",
        "err_prefix": "Помилка: {err}",
        "cam_err": "Камера недоступна на цьому пристрої.",
    },
    "English": {
        "speech_locale": "en-US",
        "enter_title": "PULSE AI",
        "enter_desc": "Enter your Gemini API key once — it stays saved on your device.",
        "key_hint": "Paste AQ... key",
        "key_err": "Please enter an API key.",
        "login": "ENTER",
        "settings_btn": "Settings",
        "voice_err": "Voice input unavailable: install SpeechRecognition and PyAudio.",
        "voice_unrecognized": "Could not recognize speech, try again.",
        "cam_title": "CAMERA",
        "snap_btn": "Capture",
        "close_btn": "Close",
        "photo_selected": "Attached: {name}",
        "photo_clear": "Clear",
        "msg_hint": "Type a message or use the media buttons...",
        "welcome": "Pulse AI is ready ({device}). Pick theme, language, and font in settings!",
        "dev_pc": "PC",
        "dev_phone": "Phone",
        "settings_title": "SETTINGS",
        "theme_label": "Background Theme",
        "lang_label": "Language",
        "font_label": "Font",
        "fast_mode_label": "Fast concise replies",
        "large_font_label": "Large chat text",
        "clear_chat_btn": "Clear Chat",
        "reset_key_btn": "Change API Key",
        "sys_fast": "You are Pulse AI. Reply ultra-fast, briefly, and directly in English.",
        "sys_detail": "You are Pulse AI. Reply clearly, thoroughly, and concisely in English.",
        "err_prefix": "Error: {err}",
        "cam_err": "Camera is unavailable on this device.",
    },
}


def is_phone_device() -> bool:
    return platform in ("android", "ios")


_CLIENT_CACHE = {"key": None, "client": None}


def get_genai_client(api_key: str) -> genai.Client:
    if _CLIENT_CACHE["client"] is None or _CLIENT_CACHE["key"] != api_key:
        _CLIENT_CACHE["key"] = api_key
        _CLIENT_CACHE["client"] = genai.Client(api_key=api_key)
    return _CLIENT_CACHE["client"]


def detect_mime_type(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        return "image/jpeg"
    if ext == ".webp":
        return "image/webp"
    return "image/png"


def generate_fast_reply(
    api_key: str,
    prompt: str,
    lang_name: str,
    fast_mode: bool = True,
    image_path: str | None = None,
) -> str:
    client = get_genai_client(api_key)
    lang_cfg = LANGUAGES.get(lang_name, LANGUAGES["Русский"])
    sys_prompt = lang_cfg["sys_fast"] if fast_mode else lang_cfg["sys_detail"]

    contents: list = []
    if image_path:
        p = Path(image_path)
        if p.exists() and p.is_file():
            contents.append(
                types.Part.from_bytes(
                    data=p.read_bytes(),
                    mime_type=detect_mime_type(p),
                )
            )

    contents.append(prompt if prompt else "Опиши изображение кратко и по делу.")

    config = types.GenerateContentConfig(
        system_instruction=sys_prompt,
        max_output_tokens=380 if fast_mode else 800,
        temperature=0.2,
    )

    models_to_try = [MODEL_NAME, "gemini-2.5-flash-lite"]
    last_err: Exception | None = None

    for model_id in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_id,
                    contents=contents,
                    config=config,
                )
                return (response.text or "...").strip()
            except Exception as err:
                last_err = err
                err_str = str(err)
                if ("503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str) and attempt == 0:
                    time.sleep(0.8)
                    continue
                break

    raise last_err if last_err else RuntimeError("Unknown error")


def recognize_voice_once(locale_code: str, unknown_msg: str, missing_msg: str) -> tuple[bool, str]:
    try:
        import speech_recognition as sr  # type: ignore
    except Exception:
        return False, missing_msg

    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.35)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        text = recognizer.recognize_google(audio, language=locale_code)
        return True, text.strip()
    except sr.UnknownValueError:
        return False, unknown_msg
    except Exception as err:
        return False, str(err)


def _ecg_wave_offset(x_norm: float, beat_center: float, amp: float) -> float:
    dx = x_norm - beat_center
    if dx < -0.5:
        dx += 1.0
    elif dx > 0.5:
        dx -= 1.0

    p_wave = 0.16 * amp * (1.0 if abs(dx + 0.055) < 0.015 else 0.0)
    if -0.022 <= dx < -0.008:
        return -0.22 * amp
    if -0.008 <= dx <= 0.008:
        t = 1.0 - abs(dx) / 0.008
        return amp * (t ** 1.3)
    if 0.008 < dx <= 0.022:
        return -0.32 * amp
    return p_wave


class AnimatedBackground(FloatLayout):
    """Плавный фон на 120 FPS с разными узорами под каждую тему."""

    def __init__(self, **kwargs):
        super().__init__(size_hint=(1, 1), pos_hint={"x": 0, "y": 0}, **kwargs)
        self.theme_name = "Звездопад"
        self.effect = "starfall"
        self.bg_rgba = THEMES["Звездопад"]["bg"]
        self.particle_rgba = THEMES["Звездопад"]["particle"]
        self.particles: list[dict] = []
        self.rings: list[dict] = []
        self.ecg_shift = 0.0
        self.phase = 0.0
        self._init_effects()
        Clock.schedule_interval(self._step, 1.0 / 120.0)

    def _init_effects(self):
        w = max(Window.width, 400)
        h = max(Window.height, 600)
        self.particles = []
        for i in range(44):
            u1 = ((i * 73 + 19) % 100) / 100.0
            u2 = ((i * 41 + 7) % 100) / 100.0
            self.particles.append({
                "x": u1 * w,
                "y": u2 * h,
                "vy": dp(120 + (i % 10) * 24),
                "size": dp(2.2 + (i % 4) * 1.1),
                "len": dp(14 + (i % 6) * 5),
                "phase": i * 0.45,
            })

        self.rings = [
            {"r": dp(24 + i * 75), "speed": dp(58), "max_r": max(w, h) * 0.65}
            for i in range(4)
        ]

    def apply_theme(self, theme_name: str):
        cfg = THEMES.get(theme_name, THEMES["Звездопад"])
        self.theme_name = theme_name
        self.effect = cfg["effect"]
        self.bg_rgba = cfg["bg"]
        self.particle_rgba = cfg["particle"]

    def _step(self, dt: float):
        dt = min(dt, 0.05)
        self.phase += dt
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)

        if self.effect == "ecg_pulse":
            self.ecg_shift = (self.ecg_shift + dt * 0.24) % 1.0
        elif self.effect == "starfall":
            for p in self.particles:
                p["x"] -= dt * dp(55)
                p["y"] -= p["vy"] * dt
                if p["y"] < -p["len"] or p["x"] < -p["len"]:
                    p["x"] = ((p["x"] + w * 0.7) % (w * 1.1))
                    p["y"] = h + dp(10)
        elif self.effect == "streaks":
            for p in self.particles:
                p["x"] -= dt * dp(150)
                p["y"] -= p["vy"] * 1.65 * dt
                if p["y"] < -p["len"] or p["x"] < -p["len"]:
                    p["x"] = w + dp(10)
                    p["y"] = ((p["y"] + h * 0.6) % (h * 0.9)) + h * 0.1
        elif self.effect == "rays":
            for p in self.particles:
                p["x"] += dt * dp(180)
                p["y"] -= p["vy"] * 1.35 * dt
                if p["y"] < -p["len"] or p["x"] > w + p["len"]:
                    p["x"] = ((p["x"] - w * 0.4) % (w * 0.9))
                    p["y"] = h + dp(10)
        elif self.effect == "embers_up":
            for p in self.particles:
                p["x"] += dt * dp(22) * (1.0 if int(p["phase"]) % 2 == 0 else -1.0)
                p["y"] += p["vy"] * 0.75 * dt
                if p["y"] > h + dp(10):
                    p["x"] = ((p["x"] + w * 0.37) % w)
                    p["y"] = -dp(10)
        elif self.effect == "drift_dots":
            for p in self.particles:
                p["x"] += dt * dp(18) * (1.0 if int(p["phase"] * 10) % 2 == 0 else -1.0)
                p["y"] -= dt * dp(16)
                if p["y"] < -dp(10):
                    p["y"] = h + dp(10)
        elif self.effect == "rings":
            for rg in self.rings:
                rg["r"] += rg["speed"] * dt
                if rg["r"] > rg["max_r"]:
                    rg["r"] = dp(18)

        self._redraw()

    def _redraw(self):
        self.canvas.before.clear()
        r, g, b, a = self.particle_rgba
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        x0, y0 = self.x, self.y

        with self.canvas.before:
            Color(*self.bg_rgba)
            Rectangle(pos=(x0, y0), size=(w, h))

            if self.effect == "ecg_pulse":
                base_y = y0 + h * 0.48
                amp = min(h * 0.22, dp(110))
                steps = 110
                pts = []
                beat_pos = self.ecg_shift
                for i in range(steps + 1):
                    u = i / steps
                    px = x0 + u * w
                    u_cycle = (u * 1.5) % 1.0
                    py = base_y + _ecg_wave_offset(u_cycle, beat_pos, amp)
                    pts.extend([px, py])

                Color(r, g, b, 0.25)
                Line(points=[x0, base_y, x0 + w, base_y], width=dp(1.0))

                Color(r, g, b, a)
                Line(points=pts, width=dp(2.2))

                tip_x = x0 + ((beat_pos / 1.5) % 1.0) * w
                tip_y = base_y + _ecg_wave_offset(beat_pos, beat_pos, amp)
                dot_r = dp(5.5)
                Color(1.0, 0.35, 0.48, 0.95)
                Ellipse(pos=(tip_x - dot_r, tip_y - dot_r), size=(dot_r * 2, dot_r * 2))

            elif self.effect in ("starfall", "streaks", "rays"):
                dx = -0.35 if self.effect == "starfall" else (-0.65 if self.effect == "streaks" else 0.55)
                for p in self.particles:
                    sx = x0 + p["x"]
                    sy = y0 + p["y"]
                    Color(r, g, b, a * 0.45)
                    Line(points=[sx, sy, sx - dx * p["len"], sy + p["len"]], width=dp(1.2))
                    Color(r, g, b, a)
                    Ellipse(pos=(sx - p["size"] * 0.5, sy - p["size"] * 0.5), size=(p["size"], p["size"]))

            elif self.effect == "embers_up":
                for p in self.particles:
                    sx = x0 + p["x"]
                    sy = y0 + p["y"]
                    Color(r, g, b, a * 0.4)
                    Line(points=[sx, sy, sx, sy - p["len"] * 0.6], width=dp(1.3))
                    Color(r, g, b, a)
                    Ellipse(pos=(sx - p["size"] * 0.5, sy - p["size"] * 0.5), size=(p["size"], p["size"]))

            elif self.effect == "drift_dots":
                for p in self.particles:
                    sx = x0 + p["x"]
                    sy = y0 + p["y"]
                    pulse_a = a * (0.55 + 0.45 * abs(((self.phase + p["phase"]) % 2.0) - 1.0))
                    sz = p["size"] * 1.3
                    Color(r, g, b, pulse_a)
                    Ellipse(pos=(sx - sz * 0.5, sy - sz * 0.5), size=(sz, sz))

            elif self.effect == "wave_grid":
                cols = 7
                rows = 9
                for iy in range(1, rows):
                    gy = y0 + (iy / rows) * h
                    pts = []
                    for ix in range(0, 41):
                        ux = ix / 40.0
                        gx = x0 + ux * w
                        wy = gy + dp(10) * ((ux * 6.28 + self.phase * 2.2 + iy) % 2.0 - 1.0)
                        pts.extend([gx, wy])
                    Color(r, g, b, a * 0.35)
                    Line(points=pts, width=dp(1.1))
                for ix in range(1, cols):
                    gx = x0 + (ix / cols) * w
                    Color(r, g, b, a * 0.2)
                    Line(points=[gx, y0, gx, y0 + h], width=dp(1.0))

            elif self.effect == "rings":
                cx = x0 + w * 0.5
                cy = y0 + h * 0.5
                for rg in self.rings:
                    fade = max(0.1, 1.0 - (rg["r"] / max(rg["max_r"], 1.0)))
                    Color(r, g, b, fade * a)
                    Line(circle=(cx, cy, rg["r"]), width=dp(1.8))


def style_rounded_card(widget, bg_getter, border_getter, radius_dp=16, line_width=1.3):
    with widget.canvas.before:
        bg_col = Color(*bg_getter())
        rect = RoundedRectangle(
            pos=widget.pos,
            size=widget.size,
            radius=[dp(radius_dp)] * 4,
        )
        bd_col = Color(*border_getter())
        border_line = Line(
            rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, dp(radius_dp)),
            width=dp(line_width),
        )

    def _sync(*_):
        bg_col.rgba = bg_getter()
        rect.pos = widget.pos
        rect.size = widget.size
        rect.radius = [dp(radius_dp)] * 4
        bd_col.rgba = border_getter()
        border_line.rounded_rectangle = (
            widget.x,
            widget.y,
            widget.width,
            widget.height,
            dp(radius_dp),
        )

    widget.bind(pos=_sync, size=_sync)
    return _sync


class RoundedButton(Button):
    """Кнопка с закруглёнными краями и контуром."""

    def __init__(self, fill_rgba, border_rgba, font_name="Roboto", radius_dp=12, **kwargs):
        super().__init__(
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
            font_name=font_name,
            **kwargs,
        )
        self._fill = fill_rgba
        self._border = border_rgba
        self._rad = radius_dp
        with self.canvas.before:
            self._bg_col = Color(*self._fill)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(self._rad)] * 4)
            self._bd_col = Color(*self._border)
            self._bd_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(self._rad)),
                width=dp(1.1),
            )
        self.bind(pos=self._redraw_btn, size=self._redraw_btn)

    def set_palette(self, fill_rgba, border_rgba, font_name: str | None = None):
        self._fill = fill_rgba
        self._border = border_rgba
        self._bg_col.rgba = self._fill
        self._bd_col.rgba = self._border
        if font_name:
            self.font_name = font_name

    def _redraw_btn(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._bg_rect.radius = [dp(self._rad)] * 4
        self._bd_line.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(self._rad))


class IconActionButton(Button):
    """Узкая аккуратная кнопка с векторной иконкой (`mic`, `camera`, `gallery`)."""

    def __init__(self, icon_kind: str, fill_rgba, border_rgba, icon_rgba=(1, 0.96, 0.97, 1), radius_dp=11, **kwargs):
        super().__init__(
            text="",
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
            **kwargs,
        )
        self._kind = icon_kind
        self._fill = fill_rgba
        self._border = border_rgba
        self._icon_color = icon_rgba
        self._rad = radius_dp
        self.bind(pos=self._draw_icon_btn, size=self._draw_icon_btn)

    def set_style(self, fill_rgba, border_rgba, icon_rgba=None):
        self._fill = fill_rgba
        self._border = border_rgba
        if icon_rgba is not None:
            self._icon_color = icon_rgba
        self._draw_icon_btn()

    def _draw_icon_btn(self, *_):
        self.canvas.before.clear()
        self.canvas.after.clear()
        x, y, w, h = self.x, self.y, self.width, self.height
        cx, cy = x + w * 0.5, y + h * 0.5
        s = min(w, h)

        with self.canvas.before:
            Color(*self._fill)
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[dp(self._rad)] * 4)
            Color(*self._border)
            Line(rounded_rectangle=(x, y, w, h, dp(self._rad)), width=dp(1.1))

        with self.canvas.after:
            Color(*self._icon_color)
            if self._kind == "mic":
                mw = s * 0.17
                mh = s * 0.36
                cap_y = cy - mh * 0.12
                Line(rounded_rectangle=(cx - mw * 0.5, cap_y, mw, mh, mw * 0.5), width=dp(1.35))
                Line(points=[cx - mw * 0.25, cap_y + mh * 0.35, cx + mw * 0.25, cap_y + mh * 0.35], width=dp(1.0))
                Line(points=[cx - mw * 0.25, cap_y + mh * 0.62, cx + mw * 0.25, cap_y + mh * 0.62], width=dp(1.0))
                arc_r = mw * 1.05
                arc_cy = cap_y + mh * 0.22
                Line(circle=(cx, arc_cy, arc_r), width=dp(1.25), angle_start=120, angle_end=240)
                stem_bottom = arc_cy - arc_r - dp(3)
                Line(points=[cx, arc_cy - arc_r, cx, stem_bottom], width=dp(1.25))
                Line(points=[cx - mw * 0.7, stem_bottom, cx + mw * 0.7, stem_bottom], width=dp(1.35))

            elif self._kind == "camera":
                bw = s * 0.40
                bh = s * 0.34
                bx, by = cx - bw * 0.5, cy - bh * 0.55
                Line(rounded_rectangle=(bx, by, bw, bh, dp(3.5)), width=dp(1.3))
                Line(
                    points=[
                        cx - bw * 0.22, by + bh,
                        cx - bw * 0.12, by + bh + dp(2.8),
                        cx + bw * 0.12, by + bh + dp(2.8),
                        cx + bw * 0.22, by + bh,
                    ],
                    width=dp(1.2),
                )
                lr = min(bw, bh) * 0.28
                Line(circle=(cx, by + bh * 0.5, lr), width=dp(1.3))
                Ellipse(pos=(bx + bw - dp(5.5), by + bh - dp(5.5)), size=(dp(2.2), dp(2.2)))

            elif self._kind == "gallery":
                pw = s * 0.42
                ph = s * 0.40
                px, py = cx - pw * 0.5, cy - ph * 0.5
                Line(rounded_rectangle=(px, py, pw, ph, dp(3.5)), width=dp(1.3))
                Triangle(
                    points=[
                        px + pw * 0.12, py + ph * 0.15,
                        px + pw * 0.40, py + ph * 0.54,
                        px + pw * 0.65, py + ph * 0.15,
                    ]
                )
                Triangle(
                    points=[
                        px + pw * 0.48, py + ph * 0.15,
                        px + pw * 0.70, py + ph * 0.42,
                        px + pw * 0.88, py + ph * 0.15,
                    ]
                )
                sr = pw * 0.08
                Ellipse(pos=(px + pw * 0.72 - sr, py + ph * 0.72 - sr), size=(sr * 2, sr * 2))


class RoundedTextInput(TextInput):
    """Текстовое поле с закруглённой рамкой."""

    def __init__(self, border_rgba, font_name="Roboto", radius_dp=13, **kwargs):
        super().__init__(
            font_name=font_name,
            background_normal="",
            background_active="",
            **kwargs,
        )
        self._border = border_rgba
        self._rad = radius_dp
        with self.canvas.after:
            self._bd_col = Color(*self._border)
            self._bd_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(self._rad)),
                width=dp(1.2),
            )
        self.bind(pos=self._sync_line, size=self._sync_line)

    def set_style(self, border_rgba, font_name: str):
        self._border = border_rgba
        self._bd_col.rgba = self._border
        self.font_name = font_name

    def _sync_line(self, *_):
        self._bd_line.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(self._rad))


class SettingsMenuModal(ModalView):
    """Отдельное меню настроек с выбором темы, языка и 12 шрифтов."""

    def __init__(
        self,
        theme_name: str,
        lang_name: str,
        font_choice: str,
        fast_mode: bool,
        large_font: bool,
        on_theme,
        on_lang,
        on_font,
        on_fast_mode,
        on_large_font,
        on_clear_chat,
        on_reset_key,
        **kwargs,
    ):
        super().__init__(size_hint=(0.92, 0.84), background_color=(0.02, 0.005, 0.01, 0.78), **kwargs)
        theme_cfg = THEMES.get(theme_name, THEMES["Звездопад"])
        lang_cfg = LANGUAGES.get(lang_name, LANGUAGES["Русский"])
        ui_font = resolve_font_name(font_choice)

        box = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(11))
        style_rounded_card(box, lambda: theme_cfg["panel"], lambda: theme_cfg["border"], radius_dp=20, line_width=1.5)

        box.add_widget(Label(
            text=lang_cfg["settings_title"],
            font_name=ui_font,
            font_size=dp(20),
            bold=True,
            color=theme_cfg["bright"],
            size_hint_y=None,
            height=dp(30),
        ))

        row_theme = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), spacing=dp(10))
        row_theme.add_widget(Label(text=lang_cfg["theme_label"], font_name=ui_font, color=(0.96, 0.90, 0.92, 1), halign="left"))
        sp_theme = Spinner(
            text=theme_name,
            values=list(THEMES.keys()),
            font_name=ui_font,
            size_hint_x=None,
            width=dp(170),
            background_normal="",
            background_color=theme_cfg["user_bg"],
            color=(1, 1, 1, 1),
            font_size=dp(12),
        )
        sp_theme.bind(text=lambda _, v: on_theme(v))
        row_theme.add_widget(sp_theme)
        box.add_widget(row_theme)

        row_lang = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), spacing=dp(10))
        row_lang.add_widget(Label(text=lang_cfg["lang_label"], font_name=ui_font, color=(0.96, 0.90, 0.92, 1), halign="left"))
        sp_lang = Spinner(
            text=lang_name,
            values=list(LANGUAGES.keys()),
            font_name=ui_font,
            size_hint_x=None,
            width=dp(170),
            background_normal="",
            background_color=theme_cfg["user_bg"],
            color=(1, 1, 1, 1),
            font_size=dp(12),
        )
        sp_lang.bind(text=lambda _, v: on_lang(v))
        row_lang.add_widget(sp_lang)
        box.add_widget(row_lang)

        row_font = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), spacing=dp(10))
        row_font.add_widget(Label(text=lang_cfg["font_label"], font_name=ui_font, color=(0.96, 0.90, 0.92, 1), halign="left"))
        sp_font = Spinner(
            text=font_choice,
            values=list(FONT_CHOICES.keys()),
            font_name=ui_font,
            size_hint_x=None,
            width=dp(170),
            background_normal="",
            background_color=theme_cfg["user_bg"],
            color=(1, 1, 1, 1),
            font_size=dp(12),
        )
        sp_font.bind(text=lambda _, v: on_font(v))
        row_font.add_widget(sp_font)
        box.add_widget(row_font)

        row_fast = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(36), spacing=dp(10))
        row_fast.add_widget(Label(text=lang_cfg["fast_mode_label"], font_name=ui_font, color=(0.96, 0.90, 0.92, 1), halign="left"))
        sw_fast = Switch(active=fast_mode, size_hint_x=None, width=dp(70))
        sw_fast.bind(active=lambda _, val: on_fast_mode(val))
        row_fast.add_widget(sw_fast)
        box.add_widget(row_fast)

        row_large = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(36), spacing=dp(10))
        row_large.add_widget(Label(text=lang_cfg["large_font_label"], font_name=ui_font, color=(0.96, 0.90, 0.92, 1), halign="left"))
        sw_large = Switch(active=large_font, size_hint_x=None, width=dp(70))
        sw_large.bind(active=lambda _, val: on_large_font(val))
        row_large.add_widget(sw_large)
        box.add_widget(row_large)

        clear_btn = RoundedButton(
            text=lang_cfg["clear_chat_btn"],
            fill_rgba=theme_cfg["bot_bg"],
            border_rgba=theme_cfg["border"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(38),
        )
        clear_btn.bind(on_press=lambda *_: (on_clear_chat(), self.dismiss()))
        box.add_widget(clear_btn)

        key_btn = RoundedButton(
            text=lang_cfg["reset_key_btn"],
            fill_rgba=theme_cfg["user_bg"],
            border_rgba=theme_cfg["border"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(38),
        )
        key_btn.bind(on_press=lambda *_: (self.dismiss(), on_reset_key()))
        box.add_widget(key_btn)

        close_btn = RoundedButton(
            text=lang_cfg["close_btn"],
            fill_rgba=theme_cfg["accent"],
            border_rgba=theme_cfg["bright"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
            bold=True,
            size_hint_y=None,
            height=dp(42),
        )
        close_btn.bind(on_press=lambda *_: self.dismiss())
        box.add_widget(close_btn)

        self.add_widget(box)


class CameraCaptureModal(ModalView):
    """Съёмка фото прямо внутри приложения."""

    def __init__(self, theme_cfg: dict, lang_cfg: dict, ui_font: str, on_captured, **kwargs):
        super().__init__(size_hint=(0.92, 0.82), background_color=(0.02, 0.005, 0.01, 0.85), **kwargs)
        self.on_captured = on_captured
        self.camera_widget: Camera | None = None

        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        style_rounded_card(box, lambda: theme_cfg["panel"], lambda: theme_cfg["border"], radius_dp=20, line_width=1.5)

        box.add_widget(Label(
            text=lang_cfg["cam_title"],
            font_name=ui_font,
            font_size=dp(18),
            bold=True,
            color=theme_cfg["bright"],
            size_hint_y=None,
            height=dp(28),
        ))

        try:
            cam = Camera(resolution=(640, 480), play=True)
            self.camera_widget = cam
            box.add_widget(cam)
        except Exception:
            box.add_widget(Label(text=lang_cfg["cam_err"], font_name=ui_font, color=(1, 0.6, 0.65, 1)))

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(46))
        cancel_btn = RoundedButton(
            text=lang_cfg["close_btn"],
            fill_rgba=theme_cfg["bot_bg"],
            border_rgba=theme_cfg["border"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
        )
        cancel_btn.bind(on_press=lambda *_: self._close())

        snap_btn = RoundedButton(
            text=lang_cfg["snap_btn"],
            fill_rgba=theme_cfg["accent"],
            border_rgba=theme_cfg["bright"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
            bold=True,
            disabled=self.camera_widget is None,
        )
        snap_btn.bind(on_press=lambda *_: self._take_photo())

        btns.add_widget(cancel_btn)
        btns.add_widget(snap_btn)
        box.add_widget(btns)
        self.add_widget(box)

    def _take_photo(self):
        if self.camera_widget is None:
            return
        CAPTURES_DIR.mkdir(parents=True, exist_ok=True)
        out_path = CAPTURES_DIR / f"pulse_{int(time.time() * 1000)}.png"
        self.camera_widget.export_to_png(str(out_path))
        self.camera_widget.play = False
        self.on_captured(str(out_path))
        self.dismiss()

    def _close(self):
        if self.camera_widget is not None:
            self.camera_widget.play = False
        self.dismiss()


class KeyScreen(BoxLayout):
    def __init__(self, theme_cfg: dict, lang_cfg: dict, ui_font: str, on_saved, **kwargs):
        super().__init__(orientation="vertical", padding=dp(24), spacing=dp(14), **kwargs)
        self.add_widget(BoxLayout())

        card = BoxLayout(
            orientation="vertical",
            padding=dp(22),
            spacing=dp(12),
            size_hint_y=None,
            height=dp(280),
        )
        style_rounded_card(card, lambda: theme_cfg["panel"], lambda: theme_cfg["border"], radius_dp=22, line_width=1.5)

        card.add_widget(Label(
            text=lang_cfg["enter_title"],
            font_name=ui_font,
            font_size=dp(28),
            bold=True,
            color=theme_cfg["bright"],
            size_hint_y=None,
            height=dp(38),
            halign="left",
            text_size=(dp(340), None),
        ))
        card.add_widget(Label(
            text=lang_cfg["enter_desc"],
            font_name=ui_font,
            font_size=dp(14),
            color=(0.92, 0.78, 0.81, 1),
            size_hint_y=None,
            height=dp(42),
            halign="left",
            text_size=(dp(340), None),
        ))

        self.key_input = RoundedTextInput(
            border_rgba=theme_cfg["border"],
            font_name=ui_font,
            hint_text=lang_cfg["key_hint"],
            password=True,
            multiline=False,
            background_color=(0.15, 0.03, 0.06, 1),
            foreground_color=(1, 0.96, 0.97, 1),
            hint_text_color=(0.68, 0.44, 0.50, 1),
            size_hint_y=None,
            height=dp(46),
        )
        card.add_widget(self.key_input)

        self.err_label = Label(
            text="",
            font_name=ui_font,
            font_size=dp(12),
            color=theme_cfg["bright"],
            size_hint_y=None,
            height=dp(20),
        )
        card.add_widget(self.err_label)

        btn = RoundedButton(
            text=lang_cfg["login"],
            fill_rgba=theme_cfg["accent"],
            border_rgba=theme_cfg["bright"],
            font_name=ui_font,
            color=(1, 1, 1, 1),
            bold=True,
            size_hint_y=None,
            height=dp(48),
        )
        btn.bind(on_press=lambda *_: self._submit(on_saved, lang_cfg))
        card.add_widget(btn)

        self.add_widget(card)
        self.add_widget(BoxLayout())

    def _submit(self, on_saved, lang_cfg):
        val = (self.key_input.text or "").strip()
        if not val:
            self.err_label.text = lang_cfg["key_err"]
            return
        on_saved(val)


class ChatScreen(BoxLayout):
    def __init__(
        self,
        theme_name: str,
        lang_name: str,
        font_choice: str,
        fast_mode: bool,
        large_font: bool,
        on_theme_change,
        on_lang_change,
        on_font_change,
        on_fast_mode_change,
        on_large_font_change,
        on_reset_key,
        **kwargs,
    ):
        super().__init__(orientation="vertical", padding=dp(8), spacing=dp(8), **kwargs)
        self.theme_name = theme_name
        self.lang_name = lang_name
        self.font_choice = font_choice
        self.fast_mode = fast_mode
        self.large_font = large_font
        self.is_listening = False

        self.on_theme_change = on_theme_change
        self.on_lang_change = on_lang_change
        self.on_font_change = on_font_change
        self.on_fast_mode_change = on_fast_mode_change
        self.on_large_font_change = on_large_font_change
        self.on_reset_key = on_reset_key

        self.theme_cfg = THEMES.get(theme_name, THEMES["Звездопад"])
        self.lang_cfg = LANGUAGES.get(lang_name, LANGUAGES["Русский"])
        self.ui_font = resolve_font_name(font_choice)
        self.selected_photo: str | None = None
        self._sync_callbacks: list = []

        header = BoxLayout(
            orientation="horizontal",
            padding=(dp(14), dp(8)),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(56),
        )
        self._sync_callbacks.append(
            style_rounded_card(header, lambda: self.theme_cfg["panel"], lambda: self.theme_cfg["border"], radius_dp=16)
        )

        self.title_lbl = Label(
            text="PULSE AI",
            font_name=self.ui_font,
            font_size=dp(20),
            bold=True,
            color=self.theme_cfg["bright"],
            halign="left",
            valign="middle",
        )
        header.add_widget(self.title_lbl)

        self.settings_btn = RoundedButton(
            text=self.lang_cfg["settings_btn"],
            fill_rgba=self.theme_cfg["accent"],
            border_rgba=self.theme_cfg["bright"],
            font_name=self.ui_font,
            size_hint=(None, None),
            size=(dp(116), dp(36)),
            color=(1, 1, 1, 1),
            bold=True,
            font_size=dp(12),
        )
        self.settings_btn.bind(on_press=lambda *_: self._open_settings_menu())
        header.add_widget(self.settings_btn)
        self.add_widget(header)

        self.scroll = ScrollView(do_scroll_x=False)
        self.messages_box = BoxLayout(
            orientation="vertical",
            padding=dp(6),
            spacing=dp(10),
            size_hint_y=None,
        )
        self.messages_box.bind(minimum_height=self.messages_box.setter("height"))
        self.scroll.add_widget(self.messages_box)
        self.add_widget(self.scroll)

        self.photo_bar = BoxLayout(
            orientation="horizontal",
            padding=(dp(12), dp(4)),
            spacing=dp(8),
            size_hint_y=None,
            height=0,
            opacity=0,
        )
        self.photo_lbl = Label(
            text="",
            font_name=self.ui_font,
            font_size=dp(12),
            color=self.theme_cfg["bright"],
            halign="left",
            valign="middle",
        )
        self.clear_photo_btn = RoundedButton(
            text=self.lang_cfg["photo_clear"],
            fill_rgba=self.theme_cfg["user_bg"],
            border_rgba=self.theme_cfg["border"],
            font_name=self.ui_font,
            size_hint=(None, None),
            size=(dp(78), dp(28)),
            color=(1, 1, 1, 1),
            font_size=dp(11),
        )
        self.clear_photo_btn.bind(on_press=lambda *_: self.set_photo(None))
        self.photo_bar.add_widget(self.photo_lbl)
        self.photo_bar.add_widget(self.clear_photo_btn)
        self.add_widget(self.photo_bar)

        footer = BoxLayout(
            orientation="horizontal",
            padding=dp(8),
            spacing=dp(5),
            size_hint_y=None,
            height=dp(60),
        )
        self._sync_callbacks.append(
            style_rounded_card(footer, lambda: self.theme_cfg["panel"], lambda: self.theme_cfg["border"], radius_dp=18)
        )

        self.voice_btn = IconActionButton(
            icon_kind="mic",
            fill_rgba=self.theme_cfg["user_bg"],
            border_rgba=self.theme_cfg["border"],
            size_hint=(None, None),
            size=(dp(34), dp(40)),
        )
        self.voice_btn.bind(on_press=lambda *_: self._start_voice_input())
        footer.add_widget(self.voice_btn)

        self.cam_btn = IconActionButton(
            icon_kind="camera",
            fill_rgba=self.theme_cfg["user_bg"],
            border_rgba=self.theme_cfg["border"],
            size_hint=(None, None),
            size=(dp(34), dp(40)),
        )
        self.cam_btn.bind(on_press=lambda *_: self._open_camera())
        footer.add_widget(self.cam_btn)

        self.photo_btn = IconActionButton(
            icon_kind="gallery",
            fill_rgba=self.theme_cfg["user_bg"],
            border_rgba=self.theme_cfg["border"],
            size_hint=(None, None),
            size=(dp(34), dp(40)),
        )
        self.photo_btn.bind(on_press=lambda *_: self._open_photo_source())
        footer.add_widget(self.photo_btn)

        self.msg_input = RoundedTextInput(
            border_rgba=self.theme_cfg["border"],
            font_name=self.ui_font,
            hint_text=self.lang_cfg["msg_hint"],
            multiline=False,
            background_color=(0.15, 0.03, 0.06, 1),
            foreground_color=(1, 0.96, 0.97, 1),
            hint_text_color=(0.68, 0.44, 0.50, 1),
        )
        self.msg_input.bind(on_text_validate=lambda *_: self._send())
        footer.add_widget(self.msg_input)

        self.send_btn = RoundedButton(
            text=">>",
            fill_rgba=self.theme_cfg["accent"],
            border_rgba=self.theme_cfg["bright"],
            font_name=self.ui_font,
            bold=True,
            size_hint=(None, None),
            size=(dp(48), dp(40)),
            color=(1, 1, 1, 1),
        )
        self.send_btn.bind(on_press=lambda *_: self._send())
        footer.add_widget(self.send_btn)

        self.add_widget(footer)

        device_label = self.lang_cfg["dev_phone"] if is_phone_device() else self.lang_cfg["dev_pc"]
        self.add_message("PULSE AI", self.lang_cfg["welcome"].format(device=device_label), is_user=False)

    def update_style(self, theme_name: str, lang_name: str, font_choice: str, fast_mode: bool, large_font: bool):
        self.theme_name = theme_name
        self.lang_name = lang_name
        self.font_choice = font_choice
        self.fast_mode = fast_mode
        self.large_font = large_font
        self.theme_cfg = THEMES.get(theme_name, THEMES["Звездопад"])
        self.lang_cfg = LANGUAGES.get(lang_name, LANGUAGES["Русский"])
        self.ui_font = resolve_font_name(font_choice)

        self.title_lbl.font_name = self.ui_font
        self.title_lbl.color = self.theme_cfg["bright"]
        self.settings_btn.text = self.lang_cfg["settings_btn"]
        self.settings_btn.set_palette(self.theme_cfg["accent"], self.theme_cfg["bright"], self.ui_font)

        mic_fill = self.theme_cfg["accent"] if self.is_listening else self.theme_cfg["user_bg"]
        mic_border = self.theme_cfg["bright"] if self.is_listening else self.theme_cfg["border"]
        self.voice_btn.set_style(mic_fill, mic_border)
        self.cam_btn.set_style(self.theme_cfg["user_bg"], self.theme_cfg["border"])
        self.photo_btn.set_style(self.theme_cfg["user_bg"], self.theme_cfg["border"])

        self.clear_photo_btn.text = self.lang_cfg["photo_clear"]
        self.clear_photo_btn.set_palette(self.theme_cfg["user_bg"], self.theme_cfg["border"], self.ui_font)
        self.msg_input.hint_text = self.lang_cfg["msg_hint"]
        self.msg_input.set_style(self.theme_cfg["border"], self.ui_font)
        self.send_btn.set_palette(self.theme_cfg["accent"], self.theme_cfg["bright"], self.ui_font)
        self.photo_lbl.font_name = self.ui_font
        self.photo_lbl.color = self.theme_cfg["bright"]

        if self.selected_photo:
            self.photo_lbl.text = self.lang_cfg["photo_selected"].format(name=Path(self.selected_photo).name)

        for cb in self._sync_callbacks:
            cb()

    def _start_voice_input(self):
        if self.is_listening:
            return
        self.is_listening = True
        self.voice_btn.set_style(self.theme_cfg["accent"], self.theme_cfg["bright"])

        locale_code = self.lang_cfg["speech_locale"]
        unknown_msg = self.lang_cfg["voice_unrecognized"]
        missing_msg = self.lang_cfg["voice_err"]

        def _done(ok: bool, result: str):
            self.is_listening = False
            self.voice_btn.set_style(self.theme_cfg["user_bg"], self.theme_cfg["border"])
            if ok and result:
                current = (self.msg_input.text or "").strip()
                self.msg_input.text = f"{current} {result}".strip() if current else result
            else:
                self.add_message("PULSE AI", result, is_user=False)

        def _worker():
            ok, res = recognize_voice_once(locale_code, unknown_msg, missing_msg)
            Clock.schedule_once(lambda *_: _done(ok, res), 0)

        threading.Thread(target=_worker, daemon=True).start()

    def clear_messages(self):
        self.messages_box.clear_widgets()

    def set_photo(self, path: str | None):
        self.selected_photo = path
        if path:
            self.photo_lbl.text = self.lang_cfg["photo_selected"].format(name=Path(path).name)
            self.photo_bar.height = dp(34)
            self.photo_bar.opacity = 1
        else:
            self.photo_lbl.text = ""
            self.photo_bar.height = 0
            self.photo_bar.opacity = 0

    def _open_settings_menu(self):
        modal = SettingsMenuModal(
            theme_name=self.theme_name,
            lang_name=self.lang_name,
            font_choice=self.font_choice,
            fast_mode=self.fast_mode,
            large_font=self.large_font,
            on_theme=self.on_theme_change,
            on_lang=self.on_lang_change,
            on_font=self.on_font_change,
            on_fast_mode=self.on_fast_mode_change,
            on_large_font=self.on_large_font_change,
            on_clear_chat=self.clear_messages,
            on_reset_key=self.on_reset_key,
        )
        modal.open()

    def _open_camera(self):
        modal = CameraCaptureModal(
            theme_cfg=self.theme_cfg,
            lang_cfg=self.lang_cfg,
            ui_font=self.ui_font,
            on_captured=lambda p: self.set_photo(p),
        )
        modal.open()

    def _open_photo_source(self):
        if is_phone_device() and self._try_open_android_gallery():
            return
        self._open_file_manager()

    def _try_open_android_gallery(self) -> bool:
        if platform != "android":
            return False
        try:
            from android import activity  # type: ignore
            from jnius import autoclass  # type: ignore

            Intent = autoclass("android.content.Intent")
            MediaStore = autoclass("android.provider.MediaStore$Images$Media")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")

            request_code = 7741

            def _on_activity_result(req_code, result_code, data):
                if req_code != request_code:
                    return
                activity.unbind(on_activity_result=_on_activity_result)
                Activity = autoclass("android.app.Activity")
                if result_code == Activity.RESULT_OK and data is not None:
                    uri = data.getData()
                    if uri is not None:
                        Clock.schedule_once(lambda *_: self.set_photo(str(uri)), 0)

            activity.bind(on_activity_result=_on_activity_result)
            intent = Intent(Intent.ACTION_PICK, MediaStore.EXTERNAL_CONTENT_URI)
            intent.setType("image/*")
            PythonActivity.mActivity.startActivityForResult(intent, request_code)
            return True
        except Exception:
            return False

    def _open_file_manager(self):
        start_dir = str(Path.home() / "Pictures") if (Path.home() / "Pictures").exists() else str(BASE_DIR)
        modal = ModalView(size_hint=(0.92, 0.85), background_color=(0.06, 0.015, 0.025, 0.96))
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        style_rounded_card(box, lambda: self.theme_cfg["panel"], lambda: self.theme_cfg["border"], radius_dp=20)

        chooser = FileChooserIconView(
            path=start_dir,
            filters=["*.png", "*.jpg", "*.jpeg", "*.webp", "*.PNG", "*.JPG", "*.JPEG", "*.WEBP"],
        )
        box.add_widget(chooser)

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(44))
        cancel_btn = RoundedButton(
            text=self.lang_cfg["close_btn"],
            fill_rgba=self.theme_cfg["bot_bg"],
            border_rgba=self.theme_cfg["border"],
            font_name=self.ui_font,
            color=(1, 1, 1, 1),
        )
        ok_btn = RoundedButton(
            text="OK",
            fill_rgba=self.theme_cfg["accent"],
            border_rgba=self.theme_cfg["bright"],
            font_name=self.ui_font,
            color=(1, 1, 1, 1),
            bold=True,
        )

        def _confirm(*_):
            if chooser.selection:
                self.set_photo(chooser.selection[0])
            modal.dismiss()

        cancel_btn.bind(on_press=lambda *_: modal.dismiss())
        ok_btn.bind(on_press=_confirm)
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        box.add_widget(btns)
        modal.add_widget(box)
        modal.open()

    def add_message(self, sender: str, text: str, is_user: bool):
        wrap = BoxLayout(
            orientation="vertical",
            padding=dp(13),
            spacing=dp(5),
            size_hint_y=None,
        )
        bg_rgba = self.theme_cfg["user_bg"] if is_user else self.theme_cfg["bot_bg"]
        bd_rgba = self.theme_cfg["bright"] if is_user else self.theme_cfg["border"]
        style_rounded_card(wrap, lambda c=bg_rgba: c, lambda b=bd_rgba: b, radius_dp=16, line_width=1.15)

        body_size = dp(17) if self.large_font else dp(14.5)

        lbl_sender = Label(
            text=sender,
            font_name=self.ui_font,
            font_size=dp(11),
            bold=True,
            color=self.theme_cfg["bright"] if is_user else (0.92, 0.72, 0.76, 1),
            size_hint_y=None,
            height=dp(16),
            halign="left",
            text_size=(Window.width - dp(54), None),
        )
        lbl_body = Label(
            text=text,
            font_name=self.ui_font,
            font_size=body_size,
            color=(1, 0.97, 0.98, 1),
            size_hint_y=None,
            halign="left",
            valign="top",
            text_size=(Window.width - dp(54), None),
        )
        lbl_body.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(4)))
        wrap.bind(minimum_height=wrap.setter("height"))

        wrap.add_widget(lbl_sender)
        wrap.add_widget(lbl_body)
        self.messages_box.add_widget(wrap)
        Clock.schedule_once(lambda *_: setattr(self.scroll, "scroll_y", 0), 0.05)

    def _send(self):
        text = (self.msg_input.text or "").strip()
        photo = self.selected_photo
        if not text and not photo:
            return

        shown_text = text if text else f"[{Path(photo).name}]"
        if text and photo:
            shown_text = f"{text}\n[{Path(photo).name}]"

        self.msg_input.text = ""
        self.set_photo(None)
        self.add_message("YOU" if self.lang_name == "English" else "ТЫ", shown_text, is_user=True)

        app = App.get_running_app()
        api_key = app.get_saved_key()
        lang_now = self.lang_name
        fast_now = self.fast_mode

        def worker():
            try:
                reply = generate_fast_reply(api_key, text, lang_now, fast_mode=fast_now, image_path=photo)
            except Exception as err:
                err_tpl = LANGUAGES.get(lang_now, LANGUAGES["Русский"])["err_prefix"]
                reply = err_tpl.format(err=err)
            Clock.schedule_once(lambda *_: self.add_message("PULSE AI", reply, is_user=False), 0)

        threading.Thread(target=worker, daemon=True).start()


class PulseAIApp(App):
    def build(self):
        self.title = "Pulse AI"
        Window.maxfps = 120
        self.store = JsonStore(STORE_FILE)

        self.theme_name = self._load_pref("theme", "Звездопад", THEMES)
        self.lang_name = self._load_pref("lang", "Русский", LANGUAGES)
        self.font_choice = self._load_pref("font", "Segoe UI", FONT_CHOICES)
        self.fast_mode = self._load_bool("fast_mode", True)
        self.large_font = self._load_bool("large_font", False)

        root = FloatLayout(size_hint=(1, 1))
        self.bg_layer = AnimatedBackground()
        self.bg_layer.apply_theme(self.theme_name)
        root.add_widget(self.bg_layer)

        self.ui_holder = FloatLayout(size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
        root.add_widget(self.ui_holder)

        if self.get_saved_key():
            self._open_chat()
        else:
            self._open_key_screen()

        return root

    def _load_pref(self, field: str, default: str, allowed: dict) -> str:
        if self.store.exists("prefs"):
            val = self.store.get("prefs").get(field)
            if val in allowed:
                return val
        return default

    def _load_bool(self, field: str, default: bool) -> bool:
        if self.store.exists("prefs"):
            val = self.store.get("prefs").get(field)
            if isinstance(val, bool):
                return val
        return default

    def _save_pref(self, field: str, val):
        current = dict(self.store.get("prefs")) if self.store.exists("prefs") else {}
        current[field] = val
        self.store.put("prefs", **current)

    def get_saved_key(self) -> str:
        if self.store.exists("auth"):
            return (self.store.get("auth").get("api_key") or "").strip()
        return ""

    def _open_key_screen(self):
        self.ui_holder.clear_widgets()
        self.ui_holder.add_widget(
            KeyScreen(
                theme_cfg=THEMES[self.theme_name],
                lang_cfg=LANGUAGES[self.lang_name],
                ui_font=resolve_font_name(self.font_choice),
                on_saved=self._save_and_open_chat,
                size_hint=(1, 1),
                pos_hint={"x": 0, "y": 0},
            )
        )

    def _save_and_open_chat(self, key: str):
        self.store.put("auth", api_key=key)
        self._open_chat()

    def _reset_key(self):
        if self.store.exists("auth"):
            self.store.delete("auth")
        self._open_key_screen()

    def _sync_chat(self):
        self.bg_layer.apply_theme(self.theme_name)
        for child in self.ui_holder.children:
            if isinstance(child, ChatScreen):
                child.update_style(
                    self.theme_name,
                    self.lang_name,
                    self.font_choice,
                    self.fast_mode,
                    self.large_font,
                )

    def _on_theme_change(self, new_theme: str):
        if new_theme in THEMES:
            self.theme_name = new_theme
            self._save_pref("theme", new_theme)
            self._sync_chat()

    def _on_lang_change(self, new_lang: str):
        if new_lang in LANGUAGES:
            self.lang_name = new_lang
            self._save_pref("lang", new_lang)
            self._sync_chat()

    def _on_font_change(self, new_font: str):
        if new_font in FONT_CHOICES:
            self.font_choice = new_font
            self._save_pref("font", new_font)
            self._sync_chat()

    def _on_fast_mode_change(self, val: bool):
        self.fast_mode = bool(val)
        self._save_pref("fast_mode", self.fast_mode)
        self._sync_chat()

    def _on_large_font_change(self, val: bool):
        self.large_font = bool(val)
        self._save_pref("large_font", self.large_font)
        self._sync_chat()

    def _open_chat(self):
        self.ui_holder.clear_widgets()
        self.ui_holder.add_widget(
            ChatScreen(
                theme_name=self.theme_name,
                lang_name=self.lang_name,
                font_choice=self.font_choice,
                fast_mode=self.fast_mode,
                large_font=self.large_font,
                on_theme_change=self._on_theme_change,
                on_lang_change=self._on_lang_change,
                on_font_change=self._on_font_change,
                on_fast_mode_change=self._on_fast_mode_change,
                on_large_font_change=self._on_large_font_change,
                on_reset_key=self._reset_key,
                size_hint=(1, 1),
                pos_hint={"x": 0, "y": 0},
            )
        )


if __name__ == "__main__":
    PulseAIApp().run()