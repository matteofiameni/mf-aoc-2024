"""Brand palette of Matteo Fiameni, and the terminal theme built on it."""

from textual.theme import Theme

ARDESIA = "#263238"  # Ardesia profonda: background
ARDESIA_80 = "#515B60"  # frames
ARDESIA_60 = "#81888C"  # text not reached yet, captions
NEBBIA = "#DADCDD"  # text
GHIACCIO = "#F7F8F8"  # emphasis
AMBRA = "#C9822E"  # Ambra segnale: what runs now
VERDE = "#4A5D3A"  # Verde campo: confirmed
ROSSO = "#B3412B"  # Rosso allerta: breakpoints, rejections
PANEL = "#2E3C43"  # a step above the background, for bars

THEME = Theme(
    name="fiameni",
    primary=AMBRA,
    secondary=ARDESIA_60,
    accent=AMBRA,
    foreground=NEBBIA,
    background=ARDESIA,
    surface=ARDESIA,
    panel=PANEL,
    success=VERDE,
    warning=AMBRA,
    error=ROSSO,
    dark=True,
)


def group(value: object) -> str:
    """Integers with a space between thousands, as on the other years' panels."""
    if isinstance(value, int) and not isinstance(value, bool):
        return f"{value:,}".replace(",", " ")
    return str(value)
