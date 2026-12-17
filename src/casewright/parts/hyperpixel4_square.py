"""Pimoroni HyperPixel 4.0 Square (Touch and non-touch share the outline).
Frame as mounted on a Pi: x and y run the same way as the Pi's; the header edge is the high-y edge."""
from .base import Feature, Part

PART = Part(
    key="hyperpixel4-square",
    name="HyperPixel 4.0 Square",
    maker="Pimoroni",
    kind="hat",
    size=(84.0, 84.0),
    thickness=4.5,
    pcb_thickness=1.0,
    corner_radius=2.0,
    # 58 x 49 pattern, 4.00 in from the side edge and 6.50 in from the header edge
    holes=((4.0, 28.5), (62.0, 28.5), (4.0, 77.5), (62.0, 77.5)),
    active=(6.0, 78.0, 7.0, 79.0),
    features=(
        Feature("panel", "LCD and touch glass", body=(0.5, 83.5, 0.0, 83.5, 1.0, 4.5)),
        Feature("flex", "Display flex", body=(13.5, 62.5, -1.2, 14.0, -2.2, 0.0)),
    ),
    sources=(
        "https://forums.pimoroni.com/t/hyperpixel-4-0-square-mechanical-drawing/24468",
        "https://shop.pimoroni.com/products/hyperpixel-4-square",
    ),
    unverified=(
        "Thickness (4.5) and the position of the lit area inside the glass are measured from photos, not published.",
    ),
)
