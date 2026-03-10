#include "simple_graphics.h"

int main() {
    SDL_Surface* screen = initGraphics(640, 480, "Demo SDL");
    Uint32 rosso = SDL_MapRGB(screen->format, 255, 0, 0);
    Uint32 verde = SDL_MapRGB(screen->format, 0, 255, 0);
    Uint32 blu   = SDL_MapRGB(screen->format, 0, 0, 255);

    SDL_LockSurface(screen);
    drawCircle(screen, 100, 100, 50, rosso);
    drawRectangle(screen, 300, 300, 100, 100, verde);
    drawLine(screen, 200, 50, 400, 200, blu);
    SDL_UnlockSurface(screen);
    SDL_Flip(screen);


    if (isKeyPressed(SDLK_ESCAPE)) {
        SDLKey key = keyPressed();
        if (key == SDLK_ESCAPE) {
            drawCircle(screen, 320, 240, 100, rosso);
            // Esci se è stato premuto ESC
            return 0;
        }
    }
    while (!isKeyPressed(SDLK_ESCAPE)) {
        // Attendi che venga premuto ESC
    }
    SDL_Quit();
    return 0;
}