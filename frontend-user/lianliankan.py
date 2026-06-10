import sys

try:
    import pygame
except ImportError as e:
    print(f"Failed to import pygame: {e}")
    print("Please install pygame: pip install pygame")
    sys.exit(1)

try:
    pygame.init()
    if pygame.display.get_init() == 0:
        raise RuntimeError("Pygame display failed to initialize")
except Exception as e:
    print(f"Failed to initialize pygame: {e}")
    sys.exit(1)

try:
    from game import Game
except ImportError as e:
    print(f"Failed to import game modules: {e}")
    sys.exit(1)


def main():
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Game error: {e}")
        sys.exit(1)
    finally:
        pygame.quit()


if __name__ == '__main__':
    main()
