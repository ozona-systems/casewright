"""Raspberry Pi 5. x runs along the 85 mm edge from the microSD end to the USB/Ethernet end;
y runs along the 56 mm edge from the USB-C/HDMI edge to the GPIO edge."""
from .base import Feature, Part

T = 1.5  # PCB thickness; component heights below are measured from the top of the board
# The jacks' access leaves 0.9 mm each side and 2 mm above: at 0.4 and 0.8 a printed case was held open by them and cracked.

PART = Part(
    key="raspberry-pi-5",
    name="Raspberry Pi 5",
    maker="Raspberry Pi",
    kind="board",
    size=(85.0, 56.0),
    thickness=T,
    corner_radius=3.0,
    holes=((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)),
    features=(
        Feature("usbc", "USB-C plug and cable", at=11.2,
                body=(6.7, 15.7, -1.0, 6.4, T, T + 3.2), access=(5.0, 17.4, -60, -0.4, T - 1.65, T + 4.85)),
        Feature("hdmi0", "HDMI 0 plug", at=25.8,
                body=(22.5, 29.1, -1.3, 6.2, T, T + 3.3), access=(20.1, 31.5, -60, -0.4, T - 2.15, T + 5.65)),
        Feature("hdmi1", "HDMI 1 plug", at=39.2,
                body=(35.9, 42.5, -1.3, 6.2, T, T + 3.3), access=(33.5, 44.9, -60, -0.4, T - 2.15, T + 5.65)),
        Feature("ethernet", "Ethernet jack", at=10.2,
                body=(66.8, 88.0, 2.2, 18.2, T, T + 13.6), access=(85.6, 120, 1.3, 19.1, T - 0.2, T + 15.6)),
        Feature("usb3", "USB 3 stack", at=29.1,
                body=(70.4, 88.0, 22.5, 35.7, T, T + 16.0), access=(85.6, 120, 21.6, 36.6, T - 0.2, T + 18.0)),
        Feature("usb2", "USB 2 stack", at=47.0,
                body=(70.4, 88.0, 40.4, 53.6, T, T + 16.0), access=(85.6, 120, 39.5, 54.5, T - 0.2, T + 18.0)),
        Feature("microsd", "microSD card path", at=28.0,
                body=(-2.4, 12.6, 22.5, 33.5, -1.3, -0.3), access=(-30, 0, 22.0, 34.0, -1.9, 0.3)),
        Feature("power", "Power button and status LED", at=21.8,
                body=(-0.5, 3.0, 20.0, 23.6, T, T + 2.0), access=(-30, -0.5, 12.5, 24.0, T - 0.2, T + 3.2)),
        Feature("gpio", "40-pin header", body=(7.1, 57.9, 49.96, 55.04, T, T + 8.5)),
    ),
    sources=(
        "https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf",
    ),
    unverified=(
        "Plug envelopes (access boxes) are sized for common moulded plugs: USB-C 12.4 x 6.5, HDMI micro 11.4 x 7.8.",
    ),
)
