import pygame

UP_KEYS = {pygame.K_UP, pygame.K_w, pygame.K_z}
DOWN_KEYS = {pygame.K_DOWN, pygame.K_s}
SELECT_KEYS = {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE}

TEXT_COLOR = (255, 255, 255)
SELECTED_COLOR = (255, 255, 0)


class Menu:
    """A vertical list of options driven by the keyboard.

    Options are (action, label) pairs. `handle_key` returns the action of
    the chosen option when the player confirms, otherwise None.
    """

    def __init__(self, options: list[tuple[str, str]]) -> None:
        self.options = options
        self.selected = 0

    def reset(self) -> None:
        self.selected = 0

    def handle_key(self, key: int) -> str | None:
        if key in UP_KEYS:
            self.selected = (self.selected - 1) % len(self.options)

        elif key in DOWN_KEYS:
            self.selected = (self.selected + 1) % len(self.options)

        elif key in SELECT_KEYS:
            return self.options[self.selected][0]

        return None

    def draw(
        self,
        screen: pygame.Surface,
        font: pygame.font.Font,
        center_x: int,
        top_y: int,
        spacing: int = 55,
    ) -> None:
        for index, (_, label) in enumerate(self.options):
            selected = index == self.selected
            color = SELECTED_COLOR if selected else TEXT_COLOR

            text = font.render(label, True, color)
            rect = text.get_rect(
                center=(center_x, top_y + index * spacing)
            )

            screen.blit(text, rect)

            if selected:
                # Small arrow pointing at the chosen option.
                size = rect.height // 3
                x = rect.left - 18 - size
                y = rect.centery

                pygame.draw.polygon(
                    screen,
                    SELECTED_COLOR,
                    [
                        (x, y - size),
                        (x, y + size),
                        (x + size, y),
                    ],
                )
