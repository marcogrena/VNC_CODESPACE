#include <SDL/SDL.h>
#include <iostream>
#include <cmath>

// Funzione per impostare un pixel
void setPixel(SDL_Surface* surface, int x, int y, Uint32 color) {
    if (x < 0 || x >= surface->w || y < 0 || y >= surface->h) return;
    Uint32* pixels = (Uint32*)surface->pixels;
    pixels[(y * surface->w) + x] = color;
}

// Disegna un cerchio pieno
void drawFilledCircle(SDL_Surface* surface, int cx, int cy, int radius, Uint32 color) {
    for (int y = -radius; y <= radius; y++) {
        for (int x = -radius; x <= radius; x++) {
            if (x*x + y*y <= radius*radius) {
                setPixel(surface, cx + x, cy + y, color);
            }
        }
    }
}

// Disegna un segmento
void drawLine(SDL_Surface* surface, int x0, int y0, int x1, int y1, Uint32 color) {
    int dx = abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
    int dy = -abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
    int err = dx + dy, e2;
    while (true) {
        setPixel(surface, x0, y0, color);
        if (x0 == x1 && y0 == y1) break;
        e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
    }
}

// Disegna un quadrato riempito
void drawFilledRect(SDL_Surface* surface, int x, int y, int w, int h, Uint32 color) {
    for (int i = x; i < x + w; ++i) {
        for (int j = y; j < y + h; ++j) {
            setPixel(surface, i, j, color);
        }
    }
}

int main(int argc, char* argv[]) {
    if (SDL_Init(SDL_INIT_VIDEO) < 0) {
        std::cerr << "Impossibile inizializzare SDL: " << SDL_GetError() << std::endl;
        return 1;
    }

    SDL_Surface* screen = SDL_SetVideoMode(640, 480, 32, SDL_SWSURFACE);
    if (!screen) {
        std::cerr << "Impossibile creare la finestra: " << SDL_GetError() << std::endl;
        SDL_Quit();
        return 1;
    }

    SDL_WM_SetCaption("Finestra SDL", nullptr);

    // Blocca la superficie per disegnare
    SDL_LockSurface(screen);

    // Colori
    Uint32 rosso = SDL_MapRGB(screen->format, 255, 0, 0);
    Uint32 blu = SDL_MapRGB(screen->format, 0, 0, 255);
    Uint32 verde = SDL_MapRGB(screen->format, 0, 255, 0);

    // Disegna un cerchio rosso
    drawFilledCircle(screen, 100, 100, 50, rosso);

    // Disegna un segmento blu
    drawLine(screen, 200, 50, 400, 200, blu);

    // Disegna un quadrato verde riempito
    drawFilledRect(screen, 300, 300, 100, 100, verde);

    SDL_UnlockSurface(screen);
    SDL_Flip(screen);

    // Attendi la pressione di un tasto
    bool running = true;
    SDL_Event event;
    while (running) {
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_KEYDOWN || event.type == SDL_QUIT) {
                running = false;
            }
        }
        SDL_Delay(10);
    }

    SDL_Quit();
    return 0;
}

//compila così:  g++ sdl_window.cpp -o sdl_window -lSDL