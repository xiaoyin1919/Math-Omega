import pygame
import asyncio

import garene
import akaliw
import viktorr

WIDTH, HEIGHT = 1000, 800
BG = (11, 17, 27)
WHITE = (240, 240, 240)


async def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Math Omega - Vector Fields")

    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 48)
    title = pygame.font.Font(None, 64)

    skills = {
        pygame.K_1: garene.main,
        pygame.K_2: akaliw.main,
        pygame.K_3: viktorr.main,
    }

    running = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key in skills:
                    await skills[event.key]()

                    screen = pygame.display.set_mode(
                        (WIDTH, HEIGHT)
                    )

                elif event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BG)

        screen.blit(
            title.render("LOL Vector Fields", True, WHITE),
            (100, 100)
        )

        options = [
            "1. Garen E - Judgment",
            "2. Akali W - Twilight Shroud",
            "3. Viktor R - Arcane Storm",
        ]

        for i, name in enumerate(options):
            screen.blit(
                font.render(name, True, WHITE),
                (100, 250 + i * 90)
            )

        pygame.display.flip()

        await asyncio.sleep(0)


asyncio.run(main())