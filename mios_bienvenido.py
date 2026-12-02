#!/usr/bin/env python3
"""Asistente de bienvenida ligero para miOS GNU/Linux (GTK 3)."""

import os
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk


class MiOSWelcome:
    """Ventana de bienvenida y recorrido inicial de miOS."""

    WINDOW_WIDTH = 920
    WINDOW_HEIGHT = 640
    MIN_WIDTH = 760
    MIN_HEIGHT = 540
    CARD_WIDTH = 680
    CARD_HEIGHT = 500
    WORD_INTERVAL_MS = 3000
    FADE_INTERVAL_MS = 24
    FADE_STEP = 0.1
    ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    WORDS = (
        "Libertad",
        "Comunidad",
        "Innovación",
        "Optimización",
        "Software Libre",
        "Un Linux para ti",
    )
    ASSETS = {
        "logo": os.path.join(ASSET_DIR, "logo.png"),
        "performance": os.path.join(ASSET_DIR, "performance.png"),
        "desktop": os.path.join(ASSET_DIR, "desktop.png"),
        "youtube": os.path.join(ASSET_DIR, "youtube.png"),
        "instagram": os.path.join(ASSET_DIR, "instagram.png"),
        "mastodon": os.path.join(ASSET_DIR, "mastodon.png"),
        "telegram": os.path.join(ASSET_DIR, "telegram.png"),
        "website": os.path.join(ASSET_DIR, "website.png"),
    }

    # Reemplaza las URL base por los perfiles y el sitio oficial de miOS.
    SOCIAL_LINKS = (
        ("YouTube", "https://www.youtube.com/@mios_gnu_linux2", "youtube"),
        ("Instagram", "https://www.instagram.com/@mios_gnu_linux", "instagram"),
        ("Mastodon", "https://mastodon.social/@mios_gnu_linux", "mastodon"),
        ("Telegram - Canal", "https://t.me/mioscanaloficial", "telegram"),
        ("Telegram - Grupo", "https://t.me/mioscanaloficialchat", "telegram"),
        ("Sitio Web Oficial", "https://miosdistro.github.io", "website"),
    )

    CSS = """
    window.mios-window {
        background-image: linear-gradient(135deg, #d9eaff, #fff2c8);
        color: #173b70;
        font-family: Montserrat, "Noto Sans", sans-serif;
    }
    frame.welcome-card {
        background-color: #ffffff;
        border: 1px solid rgba(28, 73, 137, 0.14);
        border-radius: 14px;
        box-shadow: 0 16px 42px rgba(30, 67, 122, 0.18);
    }
    .slide-content { padding: 48px 78px 38px; }
    .hero-title {
        color: #153d78;
        font-size: 29px;
        font-weight: 700;
    }
    .page-title {
        color: #153d78;
        font-size: 24px;
        font-weight: 700;
    }
    .body-copy {
        color: #536985;
        font-size: 14px;
    }
    .eyebrow {
        color: #a97900;
        font-size: 11px;
        font-weight: 700;
    }
    .final-title {
        color: #315887;
        font-size: 19px;
        font-weight: 400;
    }
    .final-word {
        color: #111111;
        font-size: 54px;
        font-weight: 700;
    }
    .illustration {
        background-image: linear-gradient(135deg, #e7f1ff, #fff7df);
        border: 1px solid #d7e3f2;
        border-radius: 10px;
    }
    .illustration:hover {
        background-image: linear-gradient(135deg, #dceaff, #fff1c4);
        box-shadow: 0 6px 18px rgba(30, 67, 122, 0.14);
    }
    button {
        border-radius: 50px;
        min-height: 42px;
        transition: background-color 180ms ease, box-shadow 180ms ease;
    }
    button.primary-action {
        background-image: none;
        background-color: #f3c544;
        border: 1px solid #e2b633;
        color: #173b70;
        font-weight: 700;
        padding: 0 24px;
    }
    button.primary-action:hover {
        background-color: #ffda68;
        border-color: #d9ad2e;
        box-shadow: 0 5px 14px rgba(181, 132, 12, 0.24);
    }
    button.social-button {
        background-color: #ffffff;
        border: 1px solid #d7e1ed;
        color: #173b70;
        min-height: 54px;
        padding: 0 12px;
        transition: background-color 180ms ease, box-shadow 180ms ease;
    }
    button.social-button:hover {
        background-color: #fff8e4;
        box-shadow: 0 4px 12px rgba(30, 67, 122, 0.14);
    }
    button.nav-button {
        background-color: rgba(255, 255, 255, 0.94);
        border: 1px solid #d5e2f0;
        border-radius: 50px;
        color: #17457f;
        font-size: 27px;
        font-weight: 400;
        min-height: 46px;
        min-width: 46px;
        padding: 0;
        transition: background-color 180ms ease, box-shadow 180ms ease;
    }
    button.nav-button:hover {
        background-color: #fff7df;
        box-shadow: 0 4px 12px rgba(30, 67, 122, 0.18);
    }
    """

    def __init__(self):
        self.window = Gtk.Window(title="miOS Bienvenido")
        self.window.set_default_size(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self.window.set_size_request(self.MIN_WIDTH, self.MIN_HEIGHT)
        self.window.set_position(Gtk.WindowPosition.CENTER)
        self.window.set_resizable(True)
        self.window.get_style_context().add_class("mios-window")
        self.window.connect("destroy", self._on_destroy)

        self.current_page = 0
        self.word_index = 0
        self.word_timeout_id = 0
        self.fade_timeout_id = 0
        self.page_names = ("welcome", "performance", "desktop", "community", "miOS GNU/Linux es")

        self._ensure_assets()
        self._check_assets()
        self._install_css()
        self._build_window()
        self._show_page(0)

    def _install_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(self.CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

    @staticmethod
    def _style(widget, css_class):
        widget.get_style_context().add_class(css_class)
        return widget

    @staticmethod
    def _make_label(text, css_class, wrap=False, justify=Gtk.Justification.CENTER):
        label = Gtk.Label(label=text)
        label.set_justify(justify)
        label.set_xalign(0.5 if justify == Gtk.Justification.CENTER else 0.0)
        label.set_line_wrap(wrap)
        label.get_style_context().add_class(css_class)
        return label

    def _ensure_assets(self):
        """Crea la carpeta assets/ y genera imágenes placeholder si no existen."""
        if not os.path.isdir(self.ASSET_DIR):
            try:
                os.makedirs(self.ASSET_DIR, exist_ok=True)
            except OSError as error:
                print(
                    "No se pudo crear la carpeta de recursos %s: %s"
                    % (self.ASSET_DIR, error),
                    file=sys.stderr,
                )
                return

        palette = {
            "logo": (0x15, 0x3D, 0x78),
            "performance": (0xF3, 0xC5, 0x44),
            "desktop": (0x17, 0x3B, 0x70),
            "youtube": (0x1E, 0x88, 0xE5),
            "instagram": (0xE4, 0x40, 0x58),
            "mastodon": (0x2B, 0x4B, 0x72),
            "telegram": (0x00, 0x88, 0xCC),
            "website": (0x31, 0x58, 0x87),
        }
        for name, path in self.ASSETS.items():
            if not os.path.isfile(path):
                color = palette.get(name, (0x15, 0x3D, 0x78))
                self._generate_placeholder(path, color)

    @staticmethod
    def _generate_placeholder(path, color, width=256, height=256):
        """Genera un PNG sólido usando GdkPixbuf (sin dependencias externas)."""
        try:
            pixbuf = GdkPixbuf.Pixbuf.new(
                GdkPixbuf.Colorspace.RGB,
                True,
                8,
                width,
                height,
            )
            pixbuf.fill(color[0] << 24 | color[1] << 16 | color[2] << 8 | 0xFF)
            pixbuf.savev(path, "png", [], [])
        except GLib.Error as error:
            print(
                "No se pudo generar el asset %s: %s" % (path, error),
                file=sys.stderr,
            )

    def _check_assets(self):
        if not os.path.isdir(self.ASSET_DIR):
            print(
                "No existe la carpeta de recursos: %s" % self.ASSET_DIR,
                file=sys.stderr,
            )
            return

        missing = [
            os.path.basename(path)
            for path in self.ASSETS.values()
            if not os.path.isfile(path)
        ]
        if missing:
            print(
                "Faltan recursos en assets/: %s" % ", ".join(missing),
                file=sys.stderr,
            )

    def _asset_image(self, asset_name, width, height):
        image_path = self.ASSETS.get(asset_name, "")
        if image_path and os.path.isfile(image_path):
            try:
                pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                    image_path, width, height, True
                )
                return Gtk.Image.new_from_pixbuf(pixbuf)
            except GLib.Error as error:
                print(
                    "No se pudo cargar el asset %s: %s" % (image_path, error),
                    file=sys.stderr,
                )
        return Gtk.Image()

    def _build_window(self):
        self.canvas = Gtk.Overlay()
        self.window.add(self.canvas)

        backdrop = Gtk.Box()
        backdrop.set_hexpand(True)
        backdrop.set_vexpand(True)
        self.canvas.add(backdrop)

        self.card = self._style(Gtk.Frame(), "welcome-card")
        self.card.set_shadow_type(Gtk.ShadowType.NONE)
        self.card.set_size_request(self.CARD_WIDTH, self.CARD_HEIGHT)
        self.card.set_halign(Gtk.Align.CENTER)
        self.card.set_valign(Gtk.Align.CENTER)
        self.canvas.add_overlay(self.card)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(420)
        self.card.add(self.stack)
        self.stack.add_named(self._build_welcome_page(), "welcome")
        self.stack.add_named(
            self._build_feature_page(
                "Ligero por diseño",
                "miOS está pensado para ofrecer una experiencia ágil, aprovechar los "
                "recursos del equipo y mantener el escritorio despejado.",
                "performance",
                "Una experiencia fluida desde el primer inicio.",
            ),
            "performance",
        )
        self.stack.add_named(
            self._build_feature_page(
                "Un escritorio listo para ti",
                "Encuentra una base sencilla para trabajar, aprender y crear. "
                "Personaliza el entorno a tu manera.",
                "desktop",
                "Tu espacio, tus herramientas, tu ritmo.",
            ),
            "desktop",
        )
        self.stack.add_named(self._build_community_page(), "community")
        self.stack.add_named(self._build_final_page(), "miOS GNU/Linux es")

        self.previous_button = Gtk.Button()
        self._style(self.previous_button, "nav-button")
        self.previous_button.set_label("‹")
        self.previous_button.set_tooltip_text("Anterior")
        self.previous_button.connect("clicked", self._go_previous)
        self.canvas.add_overlay(self.previous_button)
        self.previous_button.set_halign(Gtk.Align.START)
        self.previous_button.set_valign(Gtk.Align.CENTER)
        self.previous_button.set_margin_start(18)

        self.next_button = Gtk.Button()
        self._style(self.next_button, "nav-button")
        self.next_button.set_label("›")
        self.next_button.set_tooltip_text("Siguiente")
        self.next_button.connect("clicked", self._go_next)
        self.canvas.add_overlay(self.next_button)
        self.next_button.set_halign(Gtk.Align.END)
        self.next_button.set_valign(Gtk.Align.CENTER)
        self.next_button.set_margin_end(18)

    def _new_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        page.set_halign(Gtk.Align.FILL)
        page.set_valign(Gtk.Align.CENTER)
        page.set_margin_top(34)
        page.set_margin_bottom(30)
        page.set_margin_start(76)
        page.set_margin_end(76)
        page.get_style_context().add_class("slide-content")
        return page

    def _build_welcome_page(self):
        page = self._new_page()
        eyebrow = self._make_label("Bienvenido miOS GNU/Linux", "eyebrow")
        page.pack_start(eyebrow, False, False, 0)

        logo = self._asset_image("logo", 150, 120)
        page.pack_start(logo, False, False, 0)
        title = self._make_label("Bienvenido a miOS GNU/Linux", "hero-title", True)
        page.pack_start(title, False, False, 0)
        description = self._make_label(
            "Un sistema ligero y cercano, preparado para que empieces a explorar.",
            "body-copy",
            True,
        )
        page.pack_start(description, False, False, 0)

        spacer = Gtk.Box()
        spacer.set_vexpand(True)
        page.pack_start(spacer, True, True, 0)

        self.start_button = Gtk.Button(label="Iniciar")
        self._style(self.start_button, "primary-action")
        self.start_button.set_halign(Gtk.Align.CENTER)
        self.start_button.connect("clicked", self._start_tour)
        page.pack_end(self.start_button, False, False, 4)
        return page

    def _build_feature_page(self, title, description, asset, caption):
        page = self._new_page()
        page.pack_start(self._make_label(title, "page-title", True), False, False, 0)
        page.pack_start(
            self._make_label(description, "body-copy", True), False, False, 0
        )

        frame = self._style(Gtk.Frame(), "illustration")
        frame.set_shadow_type(Gtk.ShadowType.NONE)
        frame.set_hexpand(True)
        frame.set_vexpand(True)
        frame.set_size_request(480, 220)
        image = self._asset_image(asset, 500, 230)
        image.set_halign(Gtk.Align.CENTER)
        image.set_valign(Gtk.Align.CENTER)
        frame.add(image)
        page.pack_start(frame, True, True, 4)
        page.pack_start(
            self._make_label(caption, "eyebrow", True), False, False, 0
        )
        return page

    def _build_community_page(self):
        page = self._new_page()
        title = self._make_label("Conecta con miOS", "page-title", True)
        page.pack_start(title, False, False, 0)
        description = self._make_label(
            "Novedades, conversaciones e ideas: encuentra a la comunidad en sus plataformas.",
            "body-copy",
            True,
        )
        page.pack_start(description, False, False, 5)

        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(10)
        grid.set_halign(Gtk.Align.CENTER)
        grid.set_valign(Gtk.Align.CENTER)
        grid.set_column_homogeneous(True)
        for index, (name, url, asset) in enumerate(self.SOCIAL_LINKS):
            button = Gtk.Button()
            self._style(button, "social-button")
            content = Gtk.Box(spacing=9)
            icon = self._asset_image(asset, 28, 28)
            label = Gtk.Label(label=name)
            content.pack_start(icon, False, False, 0)
            content.pack_start(label, False, False, 0)
            content.set_halign(Gtk.Align.CENTER)
            button.add(content)
            button.connect("clicked", self._open_link, url)
            button.set_hexpand(True)
            grid.attach(button, index % 2, index // 2, 1, 1)
        page.pack_start(grid, True, True, 0)
        return page

    def _build_final_page(self):
        page = self._new_page()
        title = self._make_label("miOS GNU/Linux es", "final-title")
        page.pack_start(title, False, False, 0)

        self.final_word = self._make_label(self.WORDS[0], "final-word")
        self.final_word.set_opacity(1.0)
        page.pack_start(self.final_word, False, False, 0)
        closing = self._make_label(
            "Gracias por explorar miOS Golden Grove", "body-copy", True
        )
        page.pack_start(closing, False, False, 0)
        self.exit_button = Gtk.Button(label="Seguir probando")
        self._style(self.exit_button, "primary-action")
        self.exit_button.set_halign(Gtk.Align.CENTER)
        self.exit_button.connect("clicked", self._quit)
        page.pack_start(self.exit_button, False, False, 10)
        return page

    def _show_page(self, page_index):
        was_final = self.current_page == len(self.page_names) - 1
        is_final = page_index == len(self.page_names) - 1
        if was_final and not is_final:
            if self.word_timeout_id:
                GLib.source_remove(self.word_timeout_id)
                self.word_timeout_id = 0
            if self.fade_timeout_id:
                GLib.source_remove(self.fade_timeout_id)
                self.fade_timeout_id = 0

        self.current_page = page_index
        self.stack.set_visible_child_name(self.page_names[page_index])
        show_navigation = 0 < page_index < len(self.page_names) - 1
        self.previous_button.set_visible(show_navigation)
        self.next_button.set_visible(show_navigation)

        if is_final and not self.word_timeout_id:
            self.word_timeout_id = GLib.timeout_add(
                self.WORD_INTERVAL_MS, self._change_final_word
            )

    def _start_tour(self, _button):
        self._show_page(1)

    def _go_previous(self, _button):
        if self.current_page > 0:
            self._show_page(self.current_page - 1)

    def _go_next(self, _button):
        if self.current_page < len(self.page_names) - 1:
            self._show_page(self.current_page + 1)

    def _open_link(self, _button, url):
        try:
            Gtk.show_uri_on_window(self.window, url, Gdk.CURRENT_TIME)
        except GLib.Error as error:
            print("No se pudo abrir el enlace %s: %s" % (url, error), file=sys.stderr)

    def _change_final_word(self):
        if self.current_page != len(self.page_names) - 1:
            self.word_timeout_id = 0
            return GLib.SOURCE_REMOVE
        self._fade_final_word(1.0, -self.FADE_STEP)
        return GLib.SOURCE_CONTINUE

    def _fade_final_word(self, opacity, step):
        if step < 0:
            next_opacity = max(0.0, opacity + step)
        else:
            next_opacity = min(1.0, opacity + step)
        self.final_word.set_opacity(next_opacity)
        if step < 0 and next_opacity == 0.0:
            self.word_index = (self.word_index + 1) % len(self.WORDS)
            self.final_word.set_text(self.WORDS[self.word_index])
            step = self.FADE_STEP
        if next_opacity < 1.0 or step < 0:
            self.fade_timeout_id = GLib.timeout_add(
                self.FADE_INTERVAL_MS, self._fade_final_word, next_opacity, step
            )
        else:
            self.fade_timeout_id = 0
        return GLib.SOURCE_REMOVE

    def _quit(self, _button):
        self.window.destroy()

    def _on_destroy(self, _window):
        if self.word_timeout_id:
            GLib.source_remove(self.word_timeout_id)
            self.word_timeout_id = 0
        if self.fade_timeout_id:
            GLib.source_remove(self.fade_timeout_id)
            self.fade_timeout_id = 0
        Gtk.main_quit()

    def run(self):
        self.window.show_all()
        self._show_page(self.current_page)
        Gtk.main()


def main():
    MiOSWelcome().run()


if __name__ == "__main__":
    main()
