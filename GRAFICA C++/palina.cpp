#include "simple_graphics.h"

int main() {
    SDL_Surface* screen = initGraphics(640, 480, "Cerchio Rimbalzante");

    int x = 320, y = 240;
    int r = 30;
    int dx = 3, dy = 2;
    int red = 128, green = 64, blue = 200;
    int dr = 2, dg = 3, db = 4;

    bool running = true;
    while (running) {
        SDL_Event event;
        if (SDL_PollEvent(&event)) {
            if (event.type == SDL_KEYDOWN || event.type == SDL_QUIT)
                running = false;
        }

        SDL_LockSurface(screen);
        fill(screen, SDL_MapRGB(screen->format, 0, 0, 0)); // Sfondo nero

        // Aggiorna colore
        red   = (red + dr) % 256;
        green = (green + dg) % 256;
        blue  = (blue + db) % 256;
        Uint32 colore = SDL_MapRGB(screen->format, red, green, blue);

        // Disegna il cerchio
        drawCircle(screen, x, y, r, colore);

        SDL_UnlockSurface(screen);
        refresh(screen);

        // Muovi il cerchio
        x += dx;
        y += dy;

        // Rimbalzo sui bordi
        if (x - r < 0 || x + r >= screen->w)  dx = -dx;
        if (y - r < 0 || y + r >= screen->h)  dy = -dy;

        // Riduci il delay per aumentare la fluidità
        delay(2);
    }

    SDL_Quit();
    return 0;
}