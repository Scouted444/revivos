"""Generates the extra RevivOS desktop styles (XP, Ten, Mac, Unity, GNOME 2, Chromebook).

Each style lives in config/includes.chroot/usr/share/revivos/styles/<key>/ and gets:
  style.conf, tint2rc (+ extra-*.tint2rc for second panels/docks), jgmenurc, prepend.csv,
  append.csv, preview.png, icons; plus an Openbox theme in usr/share/themes/RevivOS-<Name>/
  and a wallpaper in usr/share/backgrounds/revivos/.
All artwork is drawn here from scratch. Run from the repo root:  python3 tools/make_styles.py
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = "config/includes.chroot/usr/share"
STY = f"{ROOT}/revivos/styles"
BG = f"{ROOT}/backgrounds/revivos"
W, H = 1920, 1080


# ------------------------------------------------------------------ art helpers
def vgrad(stops, size=(W, H)):
    """Vertical gradient through a list of (pos, (r,g,b)) stops."""
    w, h = size
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                k = (t - p0) / max(1e-6, p1 - p0)
                px[0, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
                break
    return col.resize(size)


def soft(blobs, blur=28, k=8):
    s = Image.new("RGB", (W // k, H // k))
    d = ImageDraw.Draw(s)
    for (x0, y0, x1, y1, c) in blobs:
        d.ellipse([x0 / k, y0 / k, x1 / k, y1 / k], fill=c)
    return s.filter(ImageFilter.GaussianBlur(blur)).resize((W, H), Image.BICUBIC)


def grain(img, amt=0.04):
    return Image.blend(img, ImageChops.overlay(img, Image.effect_noise(img.size, 16).convert("RGB")), amt)


def ring_logo(size, color, bg=None, rounded=0.22):
    """The RevivOS mark (ring + arrow + dot) in one colour, optional rounded-square background."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        d.rounded_rectangle([0, 0, S - 1, S - 1], int(S * rounded), fill=bg)
    c, r = S / 2, S * .3
    d.arc([c - r, c - r, c + r, c + r], -50, 245, fill=color, width=int(S * .09))
    d.ellipse([c - S * .08, c - S * .08, c + S * .08, c + S * .08], fill=color)
    a = math.radians(245)
    ex, ey = c + r * math.cos(a), c + r * math.sin(a)
    s = S * .12
    d.polygon([(ex - s, ey + s * .2), (ex + s * .3, ey - s * .9), (ex + s * .6, ey + s * .8)], fill=color)
    return im.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------ wallpapers
def wall_xp():
    img = vgrad([(0, (40, 110, 220)), (0.55, (130, 185, 245)), (1, (150, 200, 250))])
    random.seed(4)
    clouds = Image.new("RGB", (W // 4, H // 4))
    d = ImageDraw.Draw(clouds)
    for _ in range(18):
        x, y = random.randrange(W // 4), random.randrange(H // 10, H // 4 - 60)
        for _ in range(6):
            r = random.randint(10, 26)
            dx, dy = random.randint(-40, 40), random.randint(-8, 8)
            d.ellipse([x + dx - r, y + dy - r // 2, x + dx + r, y + dy + r // 2], fill=(110, 110, 110))
    img = ImageChops.add(img, clouds.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC))
    hill = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(hill)
    pts = [(x, int(H * .62 - 120 * math.sin(x / W * math.pi * 1.1 + .3) - 40 * math.sin(x / W * 7))) for x in range(0, W + 8, 8)]
    hd.polygon(pts + [(W, H), (0, H)], fill=255)
    hill = hill.filter(ImageFilter.GaussianBlur(3))
    grass = vgrad([(0, (120, 200, 60)), (0.5, (70, 160, 40)), (1, (30, 110, 30))])
    grass = ImageChops.add(grass, soft([(300, 500, 1400, 1000, (30, 40, 0))]))
    img.paste(grass, (0, 0), hill)
    return grain(img, .03)


def wall_ten():
    img = vgrad([(0, (4, 10, 32)), (1, (0, 28, 70))])
    beams = Image.new("RGB", (W // 4, H // 4))
    d = ImageDraw.Draw(beams)
    for i, (x, w, c) in enumerate([(120, 60, (0, 90, 200)), (210, 26, (40, 140, 240)), (300, 90, (0, 70, 170)),
                                   (380, 30, (60, 160, 255))]):
        d.polygon([(x, 0), (x + w, 0), (x + w - 140, H // 4), (x - 140, H // 4)], fill=c)
    img = ImageChops.add(img, beams.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC))
    img = ImageChops.add(img, soft([(1100, 200, 1900, 900, (0, 40, 110))]))
    return grain(img, .03)


def wall_mac():
    img = vgrad([(0, (60, 40, 140)), (0.5, (190, 80, 140)), (1, (250, 150, 90))])
    waves = Image.new("RGB", (W, H))
    for i, (amp, off, col) in enumerate([(90, .45, (40, 30, 90)), (120, .62, (90, 40, 110)), (80, .8, (140, 50, 60))]):
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        pts = [(x, int(H * off + amp * math.sin(x / W * math.pi * 2 + i * 1.7))) for x in range(0, W + 8, 8)]
        d.polygon(pts + [(W, H), (0, H)], fill=110)
        waves.paste(Image.new("RGB", (W, H), col), (0, 0), m.filter(ImageFilter.GaussianBlur(30)))
    img = ImageChops.subtract(img, waves)
    return grain(img, .03)


def wall_unity():
    img = vgrad([(0, (233, 84, 32)), (0.45, (119, 33, 111)), (1, (44, 0, 30))])
    img = Image.blend(img, img.transpose(Image.FLIP_LEFT_RIGHT), .35)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(9):
        r = 120 + i * 90
        d.ellipse([W * .78 - r, H * .35 - r, W * .78 + r, H * .35 + r], outline=(255, 255, 255, 14), width=3)
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    return grain(base.convert("RGB"), .03)


def wall_gnome2():
    img = vgrad([(0, (52, 101, 164)), (1, (114, 159, 207))])
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(14):
        y = int(H * .55 + i * 26)
        d.line([(0, y), (W, y - 300 + i * 10)], fill=(255, 255, 255, 18), width=2)
    base = img.convert("RGBA")
    base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1)))
    return base.convert("RGB")


def wall_chromebook():
    img = vgrad([(0, (226, 236, 252)), (1, (250, 232, 240))])
    img = ImageChops.subtract(img, soft([(-200, 500, 900, 1300, (60, 30, 0)), (1200, -200, 2200, 600, (40, 20, 0)),
                                         (900, 600, 1700, 1200, (0, 40, 50))]))
    return grain(img, .02)


# ------------------------------------------------------------------ tint2 helpers
def bg_block(color, alpha=100, border=None, sides="TBLR", rounded=0, grad=0, hover=None, pressed=None):
    """One tint2 background (normal/hover/pressed)."""
    bc, ba, bw = border or ("#000000", 0, 0)
    hover = hover or (color, alpha)
    pressed = pressed or hover
    g = f"gradient_id = {grad}\ngradient_id_hover = {grad}\ngradient_id_pressed = {grad}\n" if grad else ""
    return (f"rounded = {rounded}\nborder_width = {bw}\nborder_sides = {sides}\n"
            f"background_color = {color} {alpha}\nborder_color = {bc} {ba}\n"
            f"background_color_hover = {hover[0]} {hover[1]}\nborder_color_hover = {bc} {ba}\n"
            f"background_color_pressed = {pressed[0]} {pressed[1]}\nborder_color_pressed = {bc} {ba}\n{g}\n")


def grads(*gs):
    out = ""
    for (a, b) in gs:
        out += f"gradient = vertical\nstart_color = {a}\nend_color = {b}\n\n"
    return out


def panel(items, size, position, bg_id, padding="4 2 4", shrink=0, margin="0 0", layer="top", strut="follow_size",
          transparency=1):
    return (f"panel_items = {items}\npanel_size = {size}\npanel_margin = {margin}\npanel_padding = {padding}\n"
            f"panel_background_id = {bg_id}\nwm_menu = 1\npanel_dock = 0\npanel_position = {position}\n"
            f"panel_layer = {layer}\npanel_monitor = all\npanel_shrink = {shrink}\nautohide = 0\n"
            f"strut_policy = {strut}\npanel_window_name = tint2\ndisable_transparency = {transparency}\n"
            f"mouse_effects = 1\nfont_shadow = 0\nmouse_hover_icon_asb = 100 0 12\nmouse_pressed_icon_asb = 100 0 0\n\n")


def button(icon="", text="", font="DejaVu Sans Bold 9", color="#ffffff", padding="8 4", bg=0, max_icon=0,
           tooltip="Start", lclick="jgmenu_run", rclick="revive-center"):
    s = "button = new\n"
    if icon:
        s += f"button_icon = {icon}\n"
    s += (f"button_text = {text}\nbutton_font = {font}\nbutton_font_color = {color} 100\n"
          f"button_padding = {padding}\nbutton_background_id = {bg}\nbutton_centered = 1\n"
          f"button_max_icon_size = {max_icon}\nbutton_tooltip = {tooltip}\n"
          f"button_lclick_command = {lclick}\nbutton_rclick_command = {rclick}\n\n")
    return s


def taskbar(text=True, font="DejaVu Sans 9", color="#ffffff", active_color=None, maxsize="180 30", padding="6 3 6",
            bg=0, active_bg=0, urgent_bg=0, align="left", tpad="4 0 4"):
    active_color = active_color or color
    return (f"taskbar_mode = single_desktop\ntaskbar_hide_if_empty = 0\ntaskbar_padding = {tpad}\n"
            f"taskbar_background_id = 0\ntaskbar_active_background_id = 0\ntaskbar_name = 0\n"
            f"taskbar_distribute_size = {1 if text else 0}\ntaskbar_sort_order = none\ntask_align = {align}\n"
            f"task_text = {1 if text else 0}\ntask_icon = 1\ntask_centered = {0 if text else 1}\n"
            f"urgent_nb_of_blink = 100000\ntask_maximum_size = {maxsize}\ntask_padding = {padding}\n"
            f"task_tooltip = 1\ntask_thumbnail = 0\ntask_font = {font}\ntask_font_color = {color} 100\n"
            f"task_active_font_color = {active_color} 100\ntask_iconified_font_color = {color} 70\n"
            f"task_icon_asb = 100 0 0\ntask_iconified_icon_asb = 80 0 0\ntask_background_id = {bg}\n"
            f"task_active_background_id = {active_bg}\ntask_urgent_background_id = {urgent_bg or active_bg}\n"
            f"task_iconified_background_id = {bg}\nmouse_left = toggle_iconify\nmouse_middle = close\n"
            f"mouse_right = none\nmouse_scroll_up = prev_task\nmouse_scroll_down = next_task\n\n")


def launcher(apps, size=26, bg=0, icon_bg=0, padding="4 0 4"):
    s = (f"launcher_padding = {padding}\nlauncher_background_id = {bg}\nlauncher_icon_background_id = {icon_bg}\n"
         f"launcher_icon_size = {size}\nlauncher_icon_asb = 100 0 0\nlauncher_icon_theme_override = 0\n"
         f"startup_notifications = 1\nlauncher_tooltip = 1\n")
    for a in apps:
        s += f"launcher_item_app = /usr/share/applications/{a}.desktop\n"
    return s + "\n"


def tray(bg=0, size=18, padding="6 0 6"):
    return (f"systray_padding = {padding}\nsystray_background_id = {bg}\nsystray_sort = ascending\n"
            f"systray_icon_size = {size}\nsystray_icon_asb = 100 0 0\nsystray_monitor = 1\n\n")


def clock(fmt1="%-I:%M %p", fmt2="", font1="DejaVu Sans 9", font2="DejaVu Sans 8", color="#ffffff", bg=0,
          padding="8 0"):
    s = f"time1_format = {fmt1}\ntime1_font = {font1}\n"
    if fmt2:
        s += f"time2_format = {fmt2}\ntime2_font = {font2}\n"
    return s + (f"clock_font_color = {color} 100\nclock_padding = {padding}\nclock_background_id = {bg}\n"
                f"clock_tooltip = %A, %B %d, %Y\nclock_lclick_command = galculator\n"
                f"clock_rclick_command = revive-center\n\n")


def tooltip(bg, color="#000000", font="DejaVu Sans 9"):
    return (f"tooltip_show_timeout = 0.5\ntooltip_hide_timeout = 0.1\ntooltip_padding = 6 4\n"
            f"tooltip_background_id = {bg}\ntooltip_font_color = {color} 100\ntooltip_font = {font}\n")


# ------------------------------------------------------------------ jgmenu / openbox helpers
def jgmenu(font, icons, bg, fg, sel_bg, sel_fg, border, sep, title, radius=4, width=280, halign="left",
           valign="bottom", mx=4, my=44, search=True, pad_left=6, item_radius=None, search_colors=None):
    top = 52 if search else 6
    item_radius = radius if item_radius is None else item_radius
    rc = f"""# generated by tools/make_styles.py
stay_alive          = 1
tint2_look          = 0
position_mode       = fixed
csv_cmd             = apps
menu_width          = {width}
menu_padding_top    = {top}
menu_padding_right  = 6
menu_padding_bottom = 6
menu_padding_left   = {pad_left}
menu_radius         = {radius}
menu_border         = 1
menu_halign         = {halign}
menu_valign         = {valign}
menu_margin_x       = {mx}
menu_margin_y       = {my}
sub_spacing         = 1
item_height         = 30
item_padding_x      = 8
item_radius         = {item_radius}
item_border         = 0
sep_height          = 7
font                = {font}
icon_size           = 22
icon_theme          = {icons}
arrow_string        = ›
search_typeahead    = 1
color_menu_bg       = {bg} 100
color_menu_border   = {border} 100
color_norm_bg       = #000000 0
color_norm_fg       = {fg} 100
color_sel_bg        = {sel_bg} 100
color_sel_fg        = {sel_fg} 100
color_sel_border    = {sel_bg} 0
color_sep_fg        = {sep} 100
color_title_fg      = {title} 100
color_title_bg      = #000000 0
color_scroll_ind    = {title} 100
"""
    sb, sbr = search_colors or (sel_bg, border)
    pre = ""
    if search:
        pre = (f"@rect,,8,10,{width - 16},32,{min(radius, 16)},left,top,{sbr} 100,{sb} 100,\n"
               f"@search,,16,14,{width - 32},24,{min(radius, 12)},left,top,#000000 0,#000000 0,Type to search...\n")
    pre += ("Web Browser,firefox-esr,firefox-esr\nFiles,pcmanfm,system-file-manager\n"
            "Revive Center,revive-center,revive-center\nTerminal,lxterminal,utilities-terminal\n^sep()\n")
    app = "^sep()\nSettings,revive-center --page=look,preferences-system\nPower...,revive-power,system-shutdown\n"
    return rc, pre, app


XBM = {
    "close": [0xc3, 0xe7, 0x7e, 0x3c, 0x3c, 0x7e, 0xe7, 0xc3],
    "max": [0xff, 0xff, 0x81, 0x81, 0x81, 0x81, 0x81, 0xff],
    "max_toggled": [0xfc, 0xfc, 0x84, 0xbf, 0xbf, 0xa1, 0x21, 0x3f],
    "iconify": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xff],
}
DOT = [0x3c, 0x7e, 0xff, 0xff, 0xff, 0xff, 0x7e, 0x3c]


def openbox(name, title, title_inactive, text, text_inactive, client, border, btn, btn_hover, btn_hover_img,
            menu_bg, menu_fg, menu_sel, menu_sel_fg, justify="left", dots=False, padding=(6, 4), bw=1,
            btn_style="Flat Solid"):
    def bg(key, v):
        if isinstance(v, tuple):
            return f"{key}: Flat Gradient Vertical\n{key}.color: {v[0]}\n{key}.colorTo: {v[1]}\n"
        return f"{key}: Flat Solid\n{key}.color: {v}\n"
    t = f"# RevivOS {name} Openbox theme (generated)\nborder.width: {bw}\npadding.width: {padding[0]}\n"
    t += f"padding.height: {padding[1]}\nwindow.handle.width: 0\nwindow.client.padding.width: 0\n"
    t += "window.client.padding.height: 0\n"
    t += f"window.active.border.color: {border}\nwindow.inactive.border.color: {border}\n"
    t += f"window.active.client.color: {client}\nwindow.inactive.client.color: {client}\n"
    t += bg("window.active.title.bg", title) + bg("window.inactive.title.bg", title_inactive)
    t += "window.active.label.bg: ParentRelative\nwindow.inactive.label.bg: ParentRelative\n"
    t += f"window.active.label.text.color: {text}\nwindow.inactive.label.text.color: {text_inactive}\n"
    t += f"window.label.text.justify: {justify}\n"
    for state in ("active", "inactive"):
        img = text if state == "active" else text_inactive
        t += f"window.{state}.button.unpressed.bg: ParentRelative\n"
        t += f"window.{state}.button.unpressed.image.color: {btn if state == 'active' else img}\n"
        t += f"window.{state}.button.hover.bg: {btn_style}\nwindow.{state}.button.hover.bg.color: {btn_hover}\n"
        t += f"window.{state}.button.hover.image.color: {btn_hover_img}\n"
        t += f"window.{state}.button.pressed.bg: {btn_style}\nwindow.{state}.button.pressed.bg.color: {btn_hover}\n"
        t += f"window.{state}.button.pressed.image.color: {btn_hover_img}\n"
        t += f"window.{state}.button.disabled.bg: ParentRelative\nwindow.{state}.button.disabled.image.color: {img}\n"
        t += f"window.{state}.button.toggled.bg: ParentRelative\nwindow.{state}.button.toggled.image.color: {btn}\n"
    t += f"menu.border.width: 1\nmenu.border.color: {border}\n"
    t += bg("menu.title.bg", menu_bg) + f"menu.title.text.color: {menu_fg}\nmenu.title.text.justify: left\n"
    t += bg("menu.items.bg", menu_bg) + f"menu.items.text.color: {menu_fg}\nmenu.items.disabled.text.color: #888888\n"
    t += bg("menu.items.active.bg", menu_sel) + f"menu.items.active.text.color: {menu_sel_fg}\n"
    t += "menu.separator.color: #888888\nmenu.separator.width: 1\nmenu.separator.padding.width: 6\n"
    t += "menu.separator.padding.height: 3\n"
    t += f"osd.border.width: 1\nosd.border.color: {border}\n" + bg("osd.bg", menu_bg)
    t += f"osd.label.text.color: {menu_fg}\n" + bg("osd.hilight.bg", menu_sel) + bg("osd.unhilight.bg", border)
    d = f"{ROOT}/themes/RevivOS-{name}/openbox-3"
    os.makedirs(d, exist_ok=True)
    with open(f"{d}/themerc", "w") as f:
        f.write(t)
    for k, bits in XBM.items():
        b = DOT if dots else bits
        with open(f"{d}/{k}.xbm", "w") as f:
            f.write(f"#define {k}_width 8\n#define {k}_height 8\nstatic unsigned char {k}_bits[] = {{\n "
                    + ", ".join(f"0x{v:02x}" for v in b) + " };\n")
    return f"RevivOS-{name}"


# ------------------------------------------------------------------ style writer
def write_style(key, conf, tint2rc, menu, extras=None, wall=None, wall_name=None, preview_draw=None):
    d = f"{STY}/{key}"
    os.makedirs(d, exist_ok=True)
    if wall is not None:
        wp = f"{BG}/{wall_name}"
        if wall_name.endswith(".png"):
            wall.save(wp, optimize=True)
        else:
            wall.save(wp, quality=90)
        conf["WALLPAPER"] = f"/usr/share/backgrounds/revivos/{wall_name}"
    with open(f"{d}/style.conf", "w") as f:
        for k, v in conf.items():
            f.write(f'{k}="{v}"\n')
    with open(f"{d}/tint2rc", "w") as f:
        f.write(tint2rc)
    for name, rc in (extras or {}).items():
        with open(f"{d}/extra-{name}.tint2rc", "w") as f:
            f.write(rc)
    rc, pre, app = menu
    for fn, txt in (("jgmenurc", rc), ("prepend.csv", pre), ("append.csv", app)):
        with open(f"{d}/{fn}", "w") as f:
            f.write(txt)
    if wall is not None and preview_draw and not os.path.exists(f"{d}/preview.png"):  # real screenshots win
        p = wall.resize((320, 180), Image.LANCZOS).convert("RGB")
        preview_draw(ImageDraw.Draw(p), p)
        p.save(f"{d}/preview.png")


def common_conf(name, gtk, icons, cursor, font, ob, ob_font, ob_size, layout, mode, desk_bg, fg, shadow, dark,
                gtk_fb="Arc", icon_fb="Papirus"):
    return dict(NAME=name, GTK_THEME=gtk, GTK_FALLBACK=gtk_fb, ICON_THEME=icons, ICON_FALLBACK=icon_fb,
                CURSOR_THEME=cursor, CURSOR_FALLBACK="DMZ-White", FONT=font, OB_THEME=ob, OB_FONT=ob_font,
                OB_FONT_SIZE=ob_size, OB_LAYOUT=layout, WALLPAPER="", WALLPAPER_MODE=mode, DESK_BG=desk_bg,
                DESK_FG=fg, DESK_SHADOW=shadow, DARK=dark)


def win(d, x0, y0, x1, y1, title, body, buttons_left=False, btn=(200, 60, 50)):
    d.rectangle([x0, y0, x1, y1], fill=body)
    d.rectangle([x0, y0, x1, y0 + 11], fill=title)
    bx = x0 + 4 if buttons_left else x1 - 12
    d.ellipse([bx, y0 + 3, bx + 6, y0 + 9], fill=btn)


# ================================================================== styles
os.makedirs(BG, exist_ok=True)

# ---------------- XP ----------------
d = f"{STY}/xp"
os.makedirs(d, exist_ok=True)
ring_logo(48, (255, 255, 255, 255)).save(f"{d}/start.png")
t = grads(("#3c81f3 100", "#1f4fbf 100"), ("#5ab65a 100", "#2d8f2d 100"), ("#2a96f0 100", "#1767d2 100"),
          ("#4f95f5 100", "#2b6fe0 100"), ("#1e57c8 100", "#1a49ad 100"))
t += bg_block("#245edb", 100, grad=1)                                                   # 1 panel
t += bg_block("#3a9a3a", 100, ("#1d6b1d", 100, 1), rounded=8, grad=2)                    # 2 start button
t += bg_block("#0c8ce9", 100, ("#0c59b9", 100, 1), sides="L", grad=3)                    # 3 tray
t += bg_block("#3c81f3", 100, ("#1a4bb0", 100, 1), rounded=3, grad=4)                    # 4 task
t += bg_block("#1e57c8", 100, ("#163f99", 100, 1), rounded=3, grad=5)                    # 5 task active
t += bg_block("#ffffe1", 100, ("#000000", 100, 1))                                       # 6 tooltip
t += panel("PTSC", "100% 30", "bottom center horizontal", 1, padding="0 0 4")
t += button("/usr/share/revivos/styles/xp/start.png", "start", "DejaVu Sans Bold Italic 11", "#ffffff",
            "12 2 6", 2, 18, "Click here to begin")
t += taskbar(True, "DejaVu Sans 8", "#ffffff", maxsize="170 24", bg=4, active_bg=5)
t += tray(3, 16) + clock("%-I:%M %p", "", "DejaVu Sans 8", color="#ffffff", bg=3) + tooltip(6)
ob = openbox("XP", ("#0a5ff0", "#0047d6"), ("#7a9fe8", "#6b8fd9"), "#ffffff", "#d8e4f8", "#ece9d8", "#0831d9",
             "#ffffff", "#e5462d", "#ffffff", "#ffffff", "#000000", "#316ac5", "#ffffff",
             padding=(6, 5), bw=2, btn_style="Raised Flat Solid")
write_style("xp", common_conf("XP", "Windows-XP-Luna", "Papirus", "DMZ-White", "DejaVu Sans 9", ob, "DejaVu Sans",
                              9, "NLIMC", "crop", "#3a6ea5", "#ffffff", "#000000", 0),
            t, jgmenu("DejaVu Sans 9", "Papirus", "#ffffff", "#000000", "#316ac5", "#ffffff", "#0831d9", "#d0d0d0",
                      "#1c3f94", radius=6, my=32, mx=0, search_colors=("#ffffff", "#7a96df")),
            wall=wall_xp(), wall_name="10-xp-hills.jpg",
            preview_draw=lambda d, p: (win(d, 70, 26, 250, 130, (0, 84, 227), (236, 233, 216)),
                                       d.rectangle([0, 164, 320, 180], fill=(36, 94, 219)),
                                       d.rounded_rectangle([0, 164, 44, 180], 6, fill=(58, 154, 58)),
                                       d.rectangle([270, 164, 320, 180], fill=(12, 140, 233))))

# ---------------- Ten ----------------
d = f"{STY}/ten"
os.makedirs(d, exist_ok=True)
ring_logo(48, (255, 255, 255, 255)).save(f"{d}/start.png")
t = bg_block("#101010", 94)                                                              # 1 panel
t += bg_block("#ffffff", 0, hover=("#ffffff", 12), pressed=("#ffffff", 20))              # 2 start/hover
t += bg_block("#ffffff", 0, ("#ffffff", 0, 0), hover=("#ffffff", 10))                    # 3 task
t += bg_block("#ffffff", 14, ("#76b9ed", 100, 2), sides="B", hover=("#ffffff", 20))      # 4 task active
t += bg_block("#2b2b2b", 100, ("#767676", 100, 1))                                       # 5 tooltip
t += panel("PLTSC", "100% 40", "bottom center horizontal", 1, padding="0 0 0")
t += button("/usr/share/revivos/styles/ten/start.png", "", padding="14 0", bg=2, max_icon=20)
t += launcher(["firefox-esr", "pcmanfm"], size=24, icon_bg=3, padding="0 0 0")
t += taskbar(False, "DejaVu Sans 9", maxsize="48 40", padding="12 0 0", bg=3, active_bg=4, tpad="0 0 0")
t += tray(0, 16) + clock("%-I:%M %p", "%-m/%-d/%Y", "DejaVu Sans 8", "DejaVu Sans 8", bg=2, padding="10 0")
t += tooltip(5, "#ffffff")
ob = openbox("Ten", "#ffffff", "#ffffff", "#000000", "#999999", "#ffffff", "#5a7fa8", "#000000",
             "#e81123", "#ffffff", "#f2f2f2", "#000000", "#cce4f7", "#000000", padding=(10, 7))
write_style("ten", common_conf("Ten", "Windows-10", "Papirus", "DMZ-White", "DejaVu Sans 9", ob, "DejaVu Sans", 9,
                               "NLIMC", "crop", "#0a1f4a", "#ffffff", "#000000", 0),
            t, jgmenu("DejaVu Sans 10", "Papirus-Dark", "#1f1f1f", "#ffffff", "#3a3a3a", "#ffffff", "#3a3a3a",
                      "#333333", "#76b9ed", radius=0, width=320, my=40, mx=0, search_colors=("#2b2b2b", "#555555")),
            wall=wall_ten(), wall_name="11-ten-beams.jpg",
            preview_draw=lambda d, p: (win(d, 70, 26, 250, 130, (255, 255, 255), (250, 250, 250)),
                                       d.rectangle([0, 166, 320, 180], fill=(16, 16, 16)),
                                       [d.rectangle([24 + i * 16, 169, 34 + i * 16, 177], fill=(90, 160, 230))
                                        for i in range(4)]))

# ---------------- Mac (menu bar + dock) ----------------
d = f"{STY}/mac"
os.makedirs(d, exist_ok=True)
ring_logo(48, (30, 30, 30, 255)).save(f"{d}/logo.png")
t = bg_block("#f5f5f7", 82)                                                              # 1 bar
t += bg_block("#000000", 0, hover=("#000000", 12), pressed=("#000000", 18), rounded=4)   # 2 hover
t += bg_block("#ffffff", 96, ("#c8c8c8", 100, 1), rounded=6)                             # 3 tooltip
t += panel("PPFSC", "100% 26", "top center horizontal", 1, padding="6 0 4", transparency=0)
t += button("/usr/share/revivos/styles/mac/logo.png", "", padding="8 0", bg=2, max_icon=16, tooltip="Apps")
t += button("", "Files", "DejaVu Sans Bold 9", "#1d1d1f", "8 0", 2, tooltip="Open Files", lclick="pcmanfm",
            rclick="pcmanfm")
t += tray(0, 16, "6 0 4") + clock("%a %b %-d  %-I:%M %p", "", "DejaVu Sans 9", color="#1d1d1f", bg=2)
t += tooltip(3, "#1d1d1f")
dock = bg_block("#f0f0f5", 55, ("#ffffff", 70, 1), rounded=16)                           # 1 dock
dock += bg_block("#000000", 0, hover=("#ffffff", 30))                                    # 2 icon
dock += bg_block("#000000", 0, ("#1d1d1f", 90, 3), sides="B")                            # 3 running dot
dock += bg_block("#ffffff", 96, ("#c8c8c8", 100, 1), rounded=6)                          # 4 tooltip
dock += panel("LT", "0 62", "bottom center horizontal", 1, padding="10 6 8", shrink=1, margin="0 6",
              strut="minimum", transparency=0)
dock += launcher(["pcmanfm", "firefox-esr", "revive-center", "lxterminal", "mousepad", "galculator"], size=46,
                 icon_bg=2, padding="0 0 8")
dock += taskbar(False, maxsize="54 54", padding="4 2 0", bg=2, active_bg=3, tpad="0 0 6")
dock += tooltip(4, "#1d1d1f")
ob = openbox("Mac", ("#ececec", "#d6d6d6"), "#f6f6f6", "#3a3a3a", "#a0a0a0", "#ececec", "#b8b8b8", "#ff5f57",
             "#ff5f57", "#7a0d07", "#f2f2f2", "#1d1d1f", "#2f7cf6", "#ffffff", justify="center", dots=True,
             padding=(8, 6))
write_style("mac", common_conf("Mac", "macOS", "Papirus", "DMZ-Black", "DejaVu Sans 9", ob, "DejaVu Sans", 9,
                               "CIML", "crop", "#6a3c8c", "#ffffff", "#000000", 0),
            t, jgmenu("DejaVu Sans 9", "Papirus", "#f5f5f7", "#1d1d1f", "#2f7cf6", "#ffffff", "#c8c8c8", "#d8d8d8",
                      "#6e6e73", radius=10, valign="top", my=28, mx=4, search_colors=("#ffffff", "#c8c8c8")),
            extras={"dock": dock}, wall=wall_mac(), wall_name="12-mac-waves.jpg",
            preview_draw=lambda d, p: (win(d, 70, 30, 250, 130, (230, 230, 230), (248, 248, 248), True,
                                           (255, 95, 87)),
                                       d.rectangle([0, 0, 320, 7], fill=(240, 240, 245)),
                                       d.rounded_rectangle([100, 158, 220, 176], 6, fill=(235, 235, 240)),
                                       [d.rounded_rectangle([106 + i * 19, 161, 120 + i * 19, 173], 3,
                                                            fill=c) for i, c in enumerate(
                                           [(70, 140, 240), (240, 120, 40), (60, 190, 120), (40, 40, 40),
                                            (240, 200, 40), (160, 160, 160)])]))

# ---------------- Unity ----------------
d = f"{STY}/unity"
os.makedirs(d, exist_ok=True)
ring_logo(48, (255, 255, 255, 255), bg=(233, 84, 32, 255)).save(f"{d}/bfb.png")
t = bg_block("#3c3b37", 96)                                                              # 1 top bar
t += bg_block("#000000", 0, hover=("#ffffff", 12), rounded=3)                            # 2 hover
t += bg_block("#2b2929", 100, ("#e95420", 100, 1), rounded=3)                            # 3 tooltip
t += panel("PFSC", "100% 26", "top center horizontal", 1, padding="62 0 4")
t += button("", "RevivOS Desktop", "DejaVu Sans Bold 9", "#dfdbd2", "10 0", 2, tooltip="Apps")
t += tray(0, 16, "6 0 4") + clock("%a %b %-d  %-I:%M %p", "", "DejaVu Sans 9", color="#dfdbd2", bg=2)
t += tooltip(3, "#ffffff")
lb = bg_block("#2c001e", 82)                                                             # 1 launcher bar
lb += bg_block("#ffffff", 0, ("#ffffff", 0, 0), rounded=6, hover=("#ffffff", 16))        # 2 tile
lb += bg_block("#e95420", 45, ("#e95420", 100, 1), rounded=6)                            # 3 active tile
lb += bg_block("#2b2929", 100, ("#e95420", 100, 1), rounded=3)                           # 4 tooltip
lb += panel("PLT", "100% 56", "center left vertical", 1, padding="4 6 6", margin="0 0", strut="follow_size")
lb += button("/usr/share/revivos/styles/unity/bfb.png", "", padding="0 4", bg=0, max_icon=44, tooltip="Search")
lb += launcher(["pcmanfm", "firefox-esr", "lxterminal", "revive-center", "abiword", "synaptic"], size=40,
               icon_bg=2, padding="0 4 6")
lb += taskbar(False, maxsize="48 48", padding="2 2 0", bg=2, active_bg=3, tpad="0 4 6")
lb += tooltip(4, "#ffffff")
ob = openbox("Unity", ("#4b4a45", "#3c3b37"), "#3c3b37", "#dfdbd2", "#8a877f", "#f2f1f0", "#2b2929", "#dfdbd2",
             "#e95420", "#ffffff", "#f2f1f0", "#3c3c3c", "#e95420", "#ffffff", dots=True, padding=(8, 6))
write_style("unity", common_conf("Unity", "Yaru", "Yaru", "Yaru", "DejaVu Sans 9", ob, "DejaVu Sans", 9, "CIML",
                                 "crop", "#5e2750", "#ffffff", "#000000", 0),
            t, jgmenu("DejaVu Sans 10", "Papirus-Dark", "#2c001e", "#ffffff", "#e95420", "#ffffff", "#5e2750",
                      "#5e2750", "#e95420", radius=6, valign="top", halign="left", my=30, mx=62,
                      search_colors=("#3d0a2f", "#e95420")),
            extras={"launcher": lb}, wall=wall_unity(), wall_name="13-unity.jpg",
            preview_draw=lambda d, p: (win(d, 70, 30, 250, 130, (60, 59, 55), (242, 241, 240), True, (233, 84, 32)),
                                       d.rectangle([0, 0, 320, 7], fill=(60, 59, 55)),
                                       d.rectangle([0, 8, 18, 180], fill=(44, 0, 30)),
                                       [d.rounded_rectangle([3, 12 + i * 18, 15, 24 + i * 18], 2,
                                                            fill=(233, 84, 32) if i == 0 else (120, 90, 110))
                                        for i in range(6)]))

# ---------------- GNOME 2 (classic Linux) ----------------
d = f"{STY}/gnome2"
os.makedirs(d, exist_ok=True)
ring_logo(48, (255, 255, 255, 255), bg=(52, 101, 164, 255), rounded=0.5).save(f"{d}/foot.png")
t = grads(("#efefef 100", "#d6d6d6 100"))
t += bg_block("#e8e8e8", 100, ("#a0a0a0", 100, 1), sides="B", grad=1)                    # 1 top panel
t += bg_block("#000000", 0, hover=("#ffffff", 70), rounded=2)                            # 2 hover
t += bg_block("#ffffe1", 100, ("#000000", 100, 1))                                       # 3 tooltip
t += panel("PPLFSC", "100% 26", "top center horizontal", 1, padding="2 0 4")
t += button("/usr/share/revivos/styles/gnome2/foot.png", "Applications", "DejaVu Sans 9", "#000000", "6 0", 2,
            16, "Applications")
t += button("", "Places", "DejaVu Sans 9", "#000000", "6 0", 2, tooltip="Browse folders", lclick="pcmanfm",
            rclick="pcmanfm")
t += launcher(["firefox-esr", "lxterminal"], size=20, icon_bg=2, padding="8 0 4")
t += tray(0, 16, "6 0 4") + clock("%a %b %-d, %-I:%M %p", "", "DejaVu Sans 9", color="#000000", bg=2)
t += tooltip(3)
bp = grads(("#efefef 100", "#d6d6d6 100"))
bp += bg_block("#e8e8e8", 100, ("#ffffff", 100, 1), sides="T", grad=1)                   # 1 bottom panel
bp += bg_block("#e4e4e4", 100, ("#9c9c9c", 100, 1), rounded=2, hover=("#f2f2f2", 100))   # 2 task
bp += bg_block("#c8c8c8", 100, ("#7a7a7a", 100, 1), rounded=2)                           # 3 task active
bp += bg_block("#ffffe1", 100, ("#000000", 100, 1))                                      # 4 tooltip
bp += panel("PT", "100% 26", "bottom center horizontal", 1, padding="2 2 4")
bp += button("", "▭", "DejaVu Sans 10", "#333333", "6 0", 2, tooltip="Show desktop",
             lclick="xdotool key super+d", rclick="xdotool key super+d")
bp += taskbar(True, "DejaVu Sans 9", "#000000", maxsize="200 22", padding="4 2 4", bg=2, active_bg=3)
bp += tooltip(4)
ob = openbox("GNOME2", ("#6b97c9", "#3d6ea8"), ("#d6d6d6", "#c2c2c2"), "#ffffff", "#5a5a5a", "#edeceb",
             "#3d5f8a", "#ffffff", "#ffffff", "#2d5480", "#f5f5f5", "#000000", "#86abd9", "#000000",
             justify="center", padding=(6, 4), btn_style="Raised Flat Solid")
write_style("gnome2", common_conf("GNOME 2", "Clearlooks-Phenix", "Tango", "DMZ-White", "DejaVu Sans 9", ob,
                                  "DejaVu Sans", 9, "NLIMC", "crop", "#3465a4", "#ffffff", "#000000", 0,
                                  gtk_fb="Adwaita", icon_fb="Papirus"),
            t, jgmenu("DejaVu Sans 9", "Tango", "#f5f5f5", "#000000", "#86abd9", "#000000", "#9c9c9c", "#d0d0d0",
                      "#204a87", radius=0, valign="top", my=28, mx=0, search=False),
            extras={"bottom": bp}, wall=wall_gnome2(), wall_name="14-gnome2.jpg",
            preview_draw=lambda d, p: (win(d, 70, 30, 250, 130, (80, 130, 190), (237, 236, 235)),
                                       d.rectangle([0, 0, 320, 8], fill=(230, 230, 230)),
                                       d.rectangle([0, 172, 320, 180], fill=(230, 230, 230)),
                                       d.rectangle([20, 173, 80, 179], fill=(200, 200, 200))))

# ---------------- Chromebook ----------------
d = f"{STY}/chromebook"
os.makedirs(d, exist_ok=True)
im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
ImageDraw.Draw(im).ellipse([28, 28, 164, 164], outline=(255, 255, 255, 255), width=18)
im.resize((48, 48), Image.LANCZOS).save(f"{d}/launcher.png")
t = bg_block("#202124", 80)                                                              # 1 shelf
t += bg_block("#000000", 0, hover=("#ffffff", 14), rounded=16)                           # 2 round hover
t += bg_block("#ffffff", 0, ("#ffffff", 0, 0), rounded=16, hover=("#ffffff", 14))        # 3 task
t += bg_block("#ffffff", 8, ("#8ab4f8", 100, 2), sides="B", rounded=4)                   # 4 task active
t += bg_block("#3c4043", 85, rounded=16, hover=("#5f6368", 85))                          # 5 status pill
t += bg_block("#3c4043", 100, rounded=6)                                                 # 6 tooltip
t += panel("PLTSC", "100% 48", "bottom center horizontal", 1, padding="6 0 6")
t += button("/usr/share/revivos/styles/chromebook/launcher.png", "", padding="10 0", bg=2, max_icon=22,
            tooltip="Launcher")
t += launcher(["firefox-esr", "pcmanfm", "revive-center", "lxterminal"], size=30, icon_bg=3, padding="4 0 6")
t += taskbar(False, maxsize="44 40", padding="6 2 0", bg=3, active_bg=4)
t += tray(5, 16, "8 0 6") + clock("%-I:%M", "", "DejaVu Sans 10", color="#e8eaed", bg=5, padding="12 0")
t += tooltip(6, "#e8eaed")
ob = openbox("Chromebook", "#dee1e6", "#f1f3f4", "#3c4043", "#80868b", "#ffffff", "#c4c7c5", "#3c4043",
             "#d0d3d7", "#202124", "#ffffff", "#202124", "#e8f0fe", "#1967d2", padding=(10, 8))
write_style("chromebook", common_conf("Chromebook", "Adwaita", "Papirus", "DMZ-White", "DejaVu Sans 9", ob,
                                      "DejaVu Sans", 9, "NLIMC", "crop", "#dfe8f7", "#202124", "#ffffff", 0),
            t, jgmenu("DejaVu Sans 10", "Papirus", "#ffffff", "#202124", "#e8f0fe", "#1967d2", "#dadce0", "#e8eaed",
                      "#1a73e8", radius=14, width=320, my=56, mx=6, search_colors=("#f1f3f4", "#f1f3f4")),
            wall=wall_chromebook(), wall_name="15-chromebook.jpg",
            preview_draw=lambda d, p: (win(d, 70, 26, 250, 130, (222, 225, 230), (255, 255, 255)),
                                       d.rectangle([0, 164, 320, 180], fill=(50, 52, 56)),
                                       d.ellipse([6, 166, 18, 178], outline=(255, 255, 255), width=2),
                                       [d.ellipse([28 + i * 16, 166, 40 + i * 16, 178], fill=c) for i, c in
                                        enumerate([(66, 133, 244), (251, 188, 5), (52, 168, 83)])],
                                       d.rounded_rectangle([270, 166, 316, 178], 6, fill=(80, 82, 86))))
print("styles generated")
